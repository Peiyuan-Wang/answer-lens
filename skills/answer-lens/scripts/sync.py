"""Merge evidence extracted by Codex from user-selected files into one local library."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

import catalog
from catalog import require, read, text

KINDS = {"paper", "work", "context", "note"}
SIGNALS = {"known", "explain", "applied", "goal", "preference"}


def load(folder, name, default):
    p = folder / name
    require(not p.is_symlink(), "Unexpected library symlink: " + name)
    return read(p) if p.exists() else default


def fingerprint(file):
    path = Path(file)
    require(path.is_file() and path.stat().st_size > 0, "Missing or empty input: " + path.name)
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def field(item, key, size=120):
    value = text(item[key])
    require(len(value) <= size and not any(x in value for x in ("\n", "\r", "\0")),
            "Use a short single line for " + key)
    return value


def fields(item, allowed):
    require(isinstance(item, dict) and set(item) <= set(allowed.split()), "Unexpected fields, allowed: " + allowed)


def context(sources, scope=None):
    evidence, modes, counts = [], {}, {}
    for source in sources:
        if source.get("superseded"):
            continue
        for sig in source["signals"]:
            domain = sig["scope"]
            if scope and scope != domain:
                continue
            counts[domain] = counts.get(domain, 0) + 1
            if scope:
                evidence.append(dict(sig, source=source["title"]))
                if sig["kind"] in ("known", "explain"):
                    modes.setdefault(sig["term"], set()).add(sig["kind"])
    if scope is None:
        return {"scopes": counts}
    return {"scope": scope, "levels": {k: next(iter(v)) if len(v)==1 else "lookup" for k,v in modes.items()},
            "conflicts": [k for k,v in modes.items() if len(v)>1], "evidence": evidence}


def profile(library, data):
    scope = data.get("scope", data["topic"])
    result = context(load(library, "sources.json", []), scope)
    return {"scope": scope, "levels": result["levels"]}


def source_record(item, digest, only_library):
    fields(item, "file sha256 kind title nodes links notes signals replaces")
    kind = item["kind"]
    require(kind in KINDS, "Invalid source kind")
    row = dict(sha256=digest, kind=kind, title=field(item,"title"), notes=[], signals=[])
    for note in item.get("notes", []):
        fields(note, "node point where")
        require(note["node"] != "home", "Choose a specific subject")
        n = dict(node=field(note,"node"), point=field(note,"point",400), where=field(note,"where"))
        if n not in row["notes"]:
            row["notes"].append(n)
    for sig in ([] if only_library else item.get("signals", [])):
        fields(sig, "kind scope term actor where reason")
        mode, actor = sig["kind"], sig["actor"]
        require(mode in SIGNALS and actor in ("user","creator"), "Only attributable reader evidence is allowed")
        require(actor=="user" or (kind=="work" and mode=="applied"),
                "Creator credit only supports an application example")
        require(kind!="paper", "Put explicit reader statements in a separate note or conversation")
        entry = dict(kind=mode, actor=actor, scope=field(sig,"scope"), term=field(sig,"term"),
                     where=field(sig,"where"), reason=field(sig,"reason",200))
        if entry not in row["signals"]:
            row["signals"].append(entry)
    require(row["notes"] or row["signals"], "No usable notes or signals")
    return row


def merge_structure(taxonomy, relations, item):
    subjects = {n["id"]: n for n in taxonomy["nodes"]}
    edges = {frozenset((e["left"],e["right"])):e for e in relations["links"]}
    for n in item.get("nodes", []):
        fields(n, "id title parent question basis aliases")
        key = field(n,"id")
        prior = subjects.get(key)
        if prior is not None:
            # A leaf may acquire its first subdivision. Existing classifications stay intact.
            for prop, value in n.items():
                if prop=="basis" and prop not in prior:
                    prior[prop] = text(value)
                else:
                    require(prior.get(prop)==value, "Conflicting subject: " + key)
        else:
            if n["parent"] is not None:
                require(not any(old["parent"]==n["parent"] and
                                text(n["title"]).casefold() in [s.casefold() for s in [old["title"]]+old.get("aliases",[])]
                                for old in subjects.values()), "Reuse the matching subject or alias")
            taxonomy["nodes"].append(n)
            subjects[key] = n
    for e in item.get("links", []):
        fields(e, "left right type reverse question why suggested")
        pair = frozenset((e["left"],e["right"]))
        if pair in edges:
            require(edges[pair]==e, "Already linked, omit the existing edge")
        else:
            relations["links"].append(e)
            edges[pair] = e


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def write_private(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    try:
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def publish(files):
    before = {}
    for path in files:
        require(not path.is_symlink() and (not path.exists() or path.is_file()), "Invalid output: " + str(path))
        before[path] = path.read_bytes() if path.exists() else None
    done = []
    try:
        for path, content in files.items():
            data = content.encode("utf8")
            if before[path] != data:
                path.parent.mkdir(parents=True, exist_ok=True)
                write_private(path, data)
                done.append(path)
    except Exception:
        for path in reversed(done):
            if before[path] is None:
                path.unlink(missing_ok=True)
            else:
                write_private(path, before[path])
        raise


def apply(args, sources):
    lib, out = args.library, args.directory
    batch = read(args.manifest)
    fields(batch,"sources placements")
    require(isinstance(batch["sources"],list) and batch["sources"],"Expected at least one source")
    taxonomy = load(lib,"taxonomy.json",{"nodes":[]})
    relations = load(lib,"relations.json",{})
    relations.setdefault("links",[])
    history = load(lib,"history.json",[])
    seen = {s["sha256"]:s for s in sources}
    original = len(taxonomy["nodes"]),len(relations["links"])
    new, skipped, replaced = [], [], []
    for item in batch["sources"]:
        digest = fingerprint(item["file"])
        require(digest==item["sha256"], "Input changed since inspection")
        if digest in seen:
            skipped.append(seen[digest]["title"])
            continue
        row = source_record(item,digest,args.only_library)
        if "replaces" in item:
            old = seen.get(item["replaces"])
            require(not (args.only_library and old and old["signals"]), "Library-only mode cannot retire reader evidence")
            require(old and not old.get("superseded") and old not in new, "Unknown or inactive previous version")
            old["superseded"] = digest
            replaced.append(old["title"])
        merge_structure(taxonomy,relations,item)
        new.append(row)
        seen[digest] = row
    result = dict(added=[s["title"] for s in new], skipped=skipped, replaced=replaced,
                  nodes=len(taxonomy["nodes"])-original[0], links=len(relations["links"])-original[1],
                  notes=sum(len(s["notes"]) for s in new), signals=sum(len(s["signals"]) for s in new),
                  written=False)
    if not new:
        return result
    for uid,node in batch.get("placements",{}).items():
        require(not any(r["id"]==uid and r.get("node") for r in history), "Article already assigned")
        require(taxonomy.setdefault("placements",{}).setdefault(uid,node)==node, "Do not move existing articles")
    combined = sources + new
    result["conflicts"] = {scope:c for scope in context(combined)["scopes"]
                           if (c:=context(combined,scope)["conflicts"])}
    data = {"taxonomy.json":encode(taxonomy),"relations.json":encode(relations),"sources.json":encode(combined)}
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for name, value in data.items():
            (stage/name).write_text(value,encoding="utf8")
        nodes = catalog.index(stage,history,out)
        docs = catalog.pages(nodes)
    if args.commit:
        catalog.check_destinations(out)
        files = {lib/k:v for k,v in data.items()}
        files.update({out/k:v for k,v in docs.items()})
        protected = {Path(x["file"]).resolve() for x in batch["sources"]} | {args.manifest.resolve()}
        require(not protected.intersection(p.resolve() for p in files), "Inputs overlap outputs")
        publish(files)
        result["written"] = True
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library",type=Path,default=Path("learning"))
    sub = parser.add_subparsers(dest="command",required=True)
    sub.add_parser("inspect").add_argument("files",nargs="+")
    lookup = sub.add_parser("context")
    lookup.add_argument("--scopes",action="store_true",help="List available profile scopes only")
    lookup.add_argument("--scope")
    lookup.add_argument("--node")
    ingest = sub.add_parser("apply")
    ingest.add_argument("manifest",type=Path)
    ingest.add_argument("--directory",type=Path,default=Path("outputs"))
    ingest.add_argument("--commit",action="store_true")
    ingest.add_argument("--only-library",action="store_true")
    args=parser.parse_args()
    sources = load(args.library,"sources.json",[])
    require(isinstance(sources,list),"Invalid source index")
    if args.command=="inspect":
        known = {s["sha256"]:s for s in sources}
        result = []
        for file in args.files:
            key = fingerprint(file)
            result.append(dict(file=file,sha256=key,duplicate=key in known,
                               superseded=bool(known.get(key,{}).get("superseded"))))
            known.setdefault(key,{})
    elif args.command=="context":
        result = context(sources,args.scope)
        if args.node:
            result["notes"] = [dict(n,source=s["title"]) for s in sources if not s.get("superseded")
                               for n in s["notes"] if n["node"]==args.node]
        if not args.scope and not args.node and not args.scopes:
            result["sources"] = [{k:s[k] for k in ("title","sha256","kind")} for s in sources
                                 if not s.get("superseded")]
    else:
        result = apply(args,sources)
    print(encode(result),end="")


if __name__=="__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        sys.exit(f"Sync failed: {error}")
