"""Build a portable reading page from one UTF-8 JSON object. Python 3.9+."""
import argparse
from base64 import b64encode
from html import escape
import json
import math
from pathlib import Path
import re
from string import Template
from urllib.parse import urlsplit

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def plain(value):
    check(isinstance(value, str) and value.strip(), f"Expected non-empty text, got {value!r}")
    return escape(value)


def items(value):
    check(isinstance(value, list) and value, "Expected a non-empty list")
    return value


def link(pair):
    label, url = items(pair)
    parts = urlsplit(url)
    check(parts.scheme in ("http", "https") and parts.hostname and not any(c.isspace() for c in url),
          f"Invalid source URL: {url!r}")
    return f'<a href="{plain(url)}" target="_blank" rel="noopener noreferrer">{plain(label)} ↗</a>'


THEMES = ("auto", "studio", "report", "essay", "paper", "cosmos")


def lesson_metadata(data):
    info = data['lesson']
    record = {k:info[k] for k in ('id','concept','field','level','aliases')}
    record['title'] = data['title']
    for k in ('concept','field','title'):
        plain(record[k])
    check(re.fullmatch('[a-z][a-z0-9-]{1,60}',info['id']), 'Use a short lowercase slug')
    check(type(info['level']) is int and info['level'] in (1,2,3), 'Level must be 1, 2 or 3')
    check(isinstance(info['aliases'],list), 'Aliases must be a list')
    for x in info['aliases']:
        plain(x)
    questions = items(info['questions'])
    check(len(questions)==3 and len({q['prompt'] for q in questions})==3, 'Write three different questions')
    answers = []
    for q in questions:
        for k in ('prompt','hint','why'):
            plain(q[k])
        choices = items(q['options'])
        check(2<=len(choices)<=5 and len(set(x.strip() for x in choices))==len(choices),'Use 2–5 distinct options')
        for x in choices:
            plain(x)
        check(type(q['correct']) is int and 0<=q['correct']<len(choices),'Invalid answer index')
        answers.append('ABCDE'[q['correct']])
    record['answers'] = ''.join(answers)
    record['sizes'] = [len(q['options']) for q in questions]
    def refs(parts):
        for part in parts:
            for ref in part.get('sources',[]):
                link(ref)
                yield ref[1]
            yield from refs(part.get('children',[]))
    record['sources'] = sorted(set(refs(data['sections'])))
    check(len(record['sources'])>=2, 'Provide at least two distinct checked sources near the claims')
    return record


def choose_theme(data, theme=None, scene=None):
    """Use chart structure as a fallback. The author can choose a layout explicitly."""
    selected = theme or data.get("theme", "auto")
    check(selected in THEMES, "Unknown theme")
    if selected != "auto":
        return selected
    if scene or (theme is None and data.get("scene") not in (None, "none")):
        return "cosmos"  # legacy inputs that explicitly asked for a sky scene
    if "board" in data:
        return "report"
    vis = data.get("visual", {})
    kinds = {view.get("type") for view in vis.get("views", [])}
    if "scrub" in vis or kinds.intersection({"bars", "grid", "table"}):
        return "report"
    if "flow" in kinds or any("code" in b for part in data.get("sections", [])
                               for b in part.get("body", []) if isinstance(b,dict)):
        return "studio"
    return "essay"


def image_uri(path):
    check(path.stat().st_size <= 8*1024*1024, "Image exceeds 8 MiB")
    raw = path.read_bytes()
    signatures = [(b"\xff\xd8\xff","jpeg"),(b"\x89PNG\r\n\x1a\n","png"),(b"RIFF","webp")]
    kind = next((fmt for sig,fmt in signatures if raw.startswith(sig)), None)
    check(kind and (kind!="webp" or raw[8:12]==b"WEBP"), "Use PNG, JPEG or WebP")
    return "data:image/"+kind+";base64,"+b64encode(raw).decode("ascii")


def build(data, profile=None, theme=None, scene=None, backdrop=None, design=None, images=None, library_path=None):
    override = theme is not None
    theme = choose_theme(data, theme, scene)
    space = theme == "cosmos"
    if not space and override and scene is None:
        scene = "none"
    scene = scene or data.get("scene", "orbit" if space else "none")
    check((space and scene in ("orbit","eclipse","still")) or
          (not space and scene == "none"), "Use scene only with cosmos")
    # Only the CLI caller can supply an authored extension, never the input data.
    def extension(name):
        if design is None:
            return ""
        file = Path(design) / name
        return file.read_text(encoding="utf8") if file.is_file() else ""
    if design is not None:
        check(Path(design).is_dir() and (any(extension(x) for x in ("cover.html", "style.css", "script.js"))
                                           or any(Path(design).glob("section-*.html"))),
              "Design directory requires cover.html, section-N.html, style.css or script.js")
    cover = extension("cover.html")
    check(not (cover and (space or backdrop)), "Use one cover source")
    art = ""
    if backdrop:
        if not space:
            plain(data.get("image_alt"))
        uri = image_uri(Path(backdrop))
        if space:
            art = f'style="--art:url({uri})"'
        else:
            cover = f'<img class="coverImage" src="{uri}" alt="{plain(data["image_alt"])}">'

    en = data.get("lang", "zh") == "en"
    def tr(cn, eng):
        return eng if en else cn

    terms = data.get("terms", {})
    scope = data.get("scope", data["topic"])
    modes = {"known":tr("已掌握","Familiar"), "lookup":tr("按需查","On demand"),
             "explain":tr("讲一下","Explain")}
    levels = dict(data.get("levels", {}))
    hints = data.get("hints", {})
    check((levels.keys() | hints.keys()) <= terms.keys(), "Unknown term in levels or hints")
    if profile is not None:
        check(profile["scope"] == scope, "Profile scope does not match this page")
        levels = {**{k:v for k,v in profile["levels"].items() if k in terms}, **levels}
    check(all(v in modes for v in levels.values()), "Use known, lookup or explain")
    prefs, controls = '', []
    glossary = {}
    for i, (term, definition) in enumerate(terms.items()):
        glossary[term] = (f'def-{i}', plain(term), plain(definition))
        selected = levels.get(term, "lookup")
        options = ''.join(f'<option value="{v}"{" selected" if v == selected else ""}>{label}</option>'
                          for v,label in modes.items())
        controls.append(f'<label><span>{plain(term)}</span><select data-id="def-{i}">{options}</select></label>')
    if controls:
        prefs = (f'<details class="prefs" data-scope="{plain(scope)}"><summary>'
                 + tr('按概念调整解释','Adjust explanations') + '</summary>'
                 + ''.join(controls) + '<p>'
                 + tr('选择“讲一下”，首次出现时会补一句解释。设置只在本页生效，导出的文件可交给下次对话。',
                      'Explain adds a note on first use. Changes last for this page only. Export to reuse in another chat.')
                 + '</p><button type="button">' + tr('导出阅读偏好','Export preferences') + '</button></details>')

    def rich(s):
        def markup(m):
            if m.group(2):
                return '<strong>' + escape(m.group(2)) + '</strong>'
            key = m.group(1)
            check(key in glossary, f"Undefined term: {key}")
            anchor, title, _ = glossary[key]
            hint = plain(hints.get(key, terms[key]))
            if not en:
                hint = re.sub(r"(?<!。)。$", "", hint.rstrip()) or hint
            note = f'（{hint}）' if not en else f' ({hint})'
            return f'<a class="term" href="#{anchor}">{title}</a><span class="hint" hidden>{note}</span>'
        plain(s)
        pattern = r'\[\[([^\[\]\n]+)\]\]|\*\*([^*\n]+)\*\*'
        # Escape plain text before inserting any markup, keeping term keys intact.
        parts, pos = [], 0
        for match in re.finditer(pattern, s):
            parts.extend([escape(s[pos:match.start()]), markup(match)])
            pos = match.end()
        return ''.join(parts) + escape(s[pos:])

    def diagram(d):
        kind = d["type"]
        targets = d.get("targets")
        if targets is not None:
            check(tree and kind in ("flow","mindmap","decision") and
                  isinstance(targets,list) and len(targets)==len(d["items"]) and
                  all(v is None or (isinstance(v,str) and v in destinations) for v in targets),
                  "Use one existing tree path or null for each diagram item")

        def jump_link(i):
            if not targets or not targets[i]:
                return ""
            target = targets[i]
            return (f'<a class="jumpNode" href="#{target}">'
                    f'<span>{tr("进入","Open")} {plain(destinations[target])}</span>↗</a>' )
        if kind == "image":
            name = d["file"]
            check(images and isinstance(name,str) and name not in (".","..") and
                  Path(name).name == name and not name.startswith("."),
                  "Use --images and a single local filename")
            path = Path(images) / name
            check(not path.is_symlink() and path.is_file(), "Expected regular image file")
            return (f'<img class="lensImage" src="{image_uri(path)}" loading="lazy" '
                    f'alt="{plain(d["alt"])}">')
        rows = items(d["items"])
        if kind in ("mindmap", "decision", "timeline"):
            check(all(isinstance(r,list) and len(r)==2 for r in rows), "Expected label/value pairs")
            if kind == "timeline":
                return '<ol class="events">'+''.join(
                    f'<li><b>{rich(a)}</b><span>{rich(b)}</span></li>' for a,b in rows)+'</ol>'
            children = []
            for a,b in rows:
                content = ('<ul>'+''.join(f'<li>{rich(x)}</li>' for x in items(b))+'</ul>'
                           if kind=="mindmap" else '<p>'+rich(b)+'</p>')
                children.append(f'<li><b>{rich(a)}</b>{content}{jump_link(len(children))}</li>')
            return (f'<div class="fork {kind}"><div>{rich(d["root"])}</div>'
                    + '<ul>'+''.join(children)+'</ul></div>')
        if kind == "flow":
            return '<ol class="flow">' + ''.join(f'<li>{rich(r)}{jump_link(i)}</li>' for i,r in enumerate(rows)) + '</ol>'
        if kind == "table":
            check(all(isinstance(r, list) and len(r) == len(items(rows[0])) for r in rows),
                  "Table rows must have equal widths")
            def row(r, tag):
                return '<tr>' + ''.join(f'<{tag}>{rich(x)}</{tag}>' for x in r) + '</tr>'
            return ('<div class="scroll" tabindex="0"><table><thead>' + row(rows[0], 'th')
                    + '</thead><tbody>' + ''.join(row(r, 'td') for r in rows[1:]) + '</tbody></table></div>')
        check(kind in ("grid", "bars"), f"Unknown visual: {kind}")
        def number(n):
            return type(n) in (float, int) and math.isfinite(n) and n >= 0
        check(all(number(v) for _, v in rows), "Values must be finite non-negative numbers")
        if kind == "bars":
            high = d.get("max", max(v for _, v in rows) or 1)
            check(number(high) and high > 0 and all(v <= high for _, v in rows), "Bad axis maximum")
            unit = escape(d.get("unit", ""))
            return ''.join(f'<div class="bar">{rich(k)}<b>{v}{unit}</b>'
                           f'<meter min="0" max="{high}" value="{v}"></meter></div>' for k,v in rows)
        check(len(rows)<=4 and all(type(v) is int for _,v in rows) and 1<=sum(v for _,v in rows)<=200,
              "Grid needs 1–200 whole units and up to 4 categories")
        tiles, keys = [], []
        for i, (k,v) in enumerate(rows):
            tile = f'<i aria-hidden="true" class="tile t{i}"></i>'
            tiles.append(tile*v)
            keys.append(f'<span>{tile}{rich(k)} <b>{v}</b></span>')
        return '<div class="grid">' + ''.join(tiles) + '</div><div class="keys">' + ''.join(keys) + '</div>'

    def figure(vis):
        states = items(vis["views"])
        switches, panels = [], []
        for i, d in enumerate(states):
            label = plain(d["name"]) if len(states)>1 else ''
            if label:
                switches.append(f'<button type="button" aria-pressed="{str(i==0).lower()}">{label}</button>')
            panels.append(f'<div class="view"><b class="fallback">{label}</b>{diagram(d)}'
                          f'<div class="caption">{rich(d["caption"])}</div></div>')
        switch = '<div class="switch">' + ''.join(switches) + '</div>' if switches else ''
        if "scrub" in vis:
            check(len(states)>1, "A slider needs multiple views")
            switch = (f'<label class="scrub"><span>{plain(vis["scrub"])}</span><output>{plain(states[0]["name"])}</output>'
                      f'<input type="range" min="0" max="{len(states)-1}" value="0" step="1"'
                      f' aria-label="{plain(vis["scrub"])}" aria-valuetext="{plain(states[0]["name"])}"></label>')
        return ('<figure><figcaption>'+plain(vis["title"])+'</figcaption>'+switch+
                '<div aria-live="polite">'+''.join(panels)+'</div></figure>')

    def block(b):
        if isinstance(b, str):
            return '<p>'+rich(b)+'</p>'
        check(len(b)==1, "Use one block type per object")
        k,v = next(iter(b.items()))
        if k == "suggestion":
            return f'<aside class="suggestion"><b>{tr("建议","Suggestion")}</b><p>{rich(v)}</p></aside>'
        if k == "example":
            return f'<aside><b>{tr("举个例子","Example")}</b><p>{rich(v)}</p></aside>'
        if k == "code":
            return '<pre><code>'+plain(v)+'</code></pre>'
        if k == "visual":
            return figure(v)
        if k == "source":
            return '<p class="source">'+link(v)+'</p>'
        if k == "more":
            title, text = items(v)
            return f'<details><summary>{plain(title)}</summary><p>{rich(text)}</p></details>'
        raise ValueError(f"Unknown block: {k}")

    has_board = False
    def evidence(part):
        nonlocal has_board
        if "board" not in part:
            return ""
        from logic import board
        has_board = True
        return board(part["board"],rich)

    def key_text(part):
        key = f'<p>{rich(part["key"])}</p>'
        if "if_known" in part:
            term, text = items(part["if_known"])
            check(term in glossary, f"Undefined prerequisite: {term}")
            key = (f'<div class="adaptive" data-id="{glossary[term][0]}">{key}'
                   f'<p hidden>{rich(text)}</p></div>')
        return key

    mode = data.get("structure","auto")
    check(mode in ("board","single","tree","article","auto"),"Unknown structure")
    single = mode in ("single","board") or (mode=="auto" and "board" in data and not data.get("sections"))
    check(mode!="board" or "board" in data,"structure=board requires a board")
    lesson = data.get("lesson")
    if single:
        check(data.get("sections",[])==[] and "children" not in data and "split" not in data,
              "Use sections only with tree or article")
        check(lesson is None,"Use structure=tree for lessons")
        sections = []
    else:
        sections = items(data["sections"])
    if lesson is not None:
        lesson_metadata(data)
        sections = sections + [dict(title=tr("三题自测","Check your understanding"),
                                     summary=tr("辨认原理、推算结果、迁移应用","Principle, prediction, transfer"),
                                     key=tr("先独立选答。需要时再展开提示，提交后查看解析。","Try first. Open a hint if needed, then check your answers."))]

    def supplement(part):
        refs = ''.join('<p class="source">'+link(pair)+'</p>' for pair in part.get('sources',[]))
        if lesson is None or part is not sections[-1]:
            return refs
        fields=[]
        for i,q in enumerate(lesson['questions']):
            choices=''.join(f'<label><input required type="radio" name="q{i}" value="{a}"><b>{a}</b>{plain(t)}</label>'
                            for a,t in zip("ABCDE",q["options"]))
            correct="ABCDE"[q["correct"]]
            fields.append(f'<fieldset data-answer="{correct}"><legend>{i+1}. {plain(q["prompt"])}</legend>'
                          + choices + '<details><summary>'+tr('一点提示','Hint')+'</summary><p>'
                          + plain(q["hint"])+'</p></details><div class="reason" hidden><b></b> '
                          + plain(q["why"])+'</div></fieldset>')
        return (f'<form class="quiz" data-lesson="{plain(lesson["id"])}">'+''.join(fields)
                + '<button type="submit">'+tr('检查答案','Check answers')+'</button>'
                + '<div class="result" aria-live="polite"></div><div class="receipt" hidden>'
                + tr('离线页面不会自动回传。把这行发给回答透镜，下次选题可参考首次作答。','Offline only. Send this line to Answer Lens to inform future lessons.')
                + '<code></code></div></form>')

    nested = any("children" in part for part in sections)
    check(not (nested and mode=="article"), "Use tree for nested sections")
    tree = nested or mode=="tree"
    check(lesson is None or tree, "Use structure=tree for lessons")
    def route(path):
        return "s" + "-".join(map(str,path)) if path else "overview"

    def collect(parts, path=()):
        for n, part in enumerate(parts,1):
            pos = path+(n,)
            yield route(pos),part["title"]
            if "children" in part:
                yield from collect(items(part["children"]),pos)
    destinations = dict(collect(sections)) if tree else {}
    root_board = evidence(data)
    check(isinstance(data.get("body", []), list), "Top-level body must be a list")
    root_body = ''.join(block(b) for b in data.get("body", []))
    nav, chapters = [], []
    if not tree:
        for n, part in enumerate(sections, 1):
            head = plain(part["title"])
            nav.append(f'<a href="#s{n}"><small>{n:02}</small>{head}</a>')
            body = ''.join(block(b) for b in part.get("body", []))
            lead = figure(part["visual"]) if "visual" in part else ""
            chapters.append(f'<section id="s{n}"><h2 data-index="{n:02}">{head}</h2>'
                            + key_text(part) + evidence(part) + lead + extension(f"section-{n}.html") + supplement(part)
                            + f'<div class="depth">{body}</div></section>')
    extra, original = '', ''
    if glossary:
        defs = ''.join(f'<div id="{a}"><dt>{k}</dt><dd>{v}</dd></div>' for a,k,v in glossary.values())
        caption = tr('概念速查','Glossary')
        nav.append(f'<a href="#terms">{caption}</a>')
        extra += f'<section id="terms"><h2>{caption}</h2><dl>{defs}</dl></section>'
    if data.get("original"):
        caption = tr('查看原文','Original')
        original = f'<a class="original" href="#original">{caption} ↗</a>'
        extra += ('<section id="original"><h2>'+tr('原文','Original')+'</h2><div class="verbatim">'
                  +plain(data["original"])+'</div></section>')
    title = plain(data["title"])
    headline = title
    if (space or theme=="studio") and '\n' in title:
        first,last=title.split('\n',1)
        headline = first+'<br><em>'+last+'</em>'
    elif (theme == "report" or space) and not root_board:
        raw_title = data["title"]
        number = re.search(r"[0-9]+(?:[.][0-9]+)?%?", raw_title)
        if number:
            headline = (escape(raw_title[:number.start()]) + "<em>" + number.group()
                        + "</em>" + escape(raw_title[number.end():]))
    visual = figure(data["visual"]) if "visual" in data else ""
    load = lambda name: (ASSETS/name).read_text(encoding="utf8")
    sky = ''
    if space:
        sky = (f'<div class="sky" {art}><canvas aria-hidden="true"></canvas></div>'
               + ('<div class="orbitControl"><button class="motion" aria-pressed="false">'
                  + tr("暂停星轨","Pause orbit")+'</button><span>'+tr("左右拖动星球","Drag to rotate")+'</span></div>'
                  if scene!="still" else ''))
    css = load("style.css")
    js = load("reader.js")
    if space:
        css += load("cosmos.css")
        js += "\n;" + load("orbit.js")
    elif theme != "paper":
        css += load("layouts.css")
    feature = f'<div class="cover">{cover}</div>' if cover else ("" if space else visual)
    chart = visual if space or cover else ""
    if not single and not tree and theme=="studio" and not feature:
        feature = '<div class="map">' + ''.join(nav[:len(data["sections"])]) + '</div>'
    jump = ""
    if not single and not tree and (space or theme=="studio"):
        label = plain(data.get("jump",tr("探索图解","Explore") if chart else tr("开始阅读","Read")))
        jump = f'<a class="jump" href="#reading">{label} <span>↓</span></a>'
    tools = folderbar = roadmap = ""
    if not single:
        root_body += supplement(data)
        root_detail = ('<div class="rootDetail">'+root_body+'</div>') if root_body else ''
        chart = (root_board if tree else "") + chart + root_detail
    if tree:
        css += "\n" + load("tree.css")
        js += "\n;" + load("tree.js")
        overview = tr("总览","Overview")
        pages = []

        structured = "split" in data
        aids, aid_links = [], []
        def branches(parts, parent, path=(), parents=()):
            links, outline = [], []
            if structured:
                check("split" in parent, f"{route(path)} needs a reason for its subtopics (split)")
            split = plain(parent["split"]) if structured else ""
            parent_title = plain(parent["title"]).replace("\n",tr(""," "))
            for n, part in enumerate(parts,1):
                pos = path+(n,)
                ident = route(pos)
                number = ".".join(f"{i:02}" for i in pos)
                head = plain(part["title"])
                summary = '<span>'+plain(part["summary"])+'</span>' if "summary" in part else ''
                aid = lesson is not None and part is sections[-1]
                badge, context = ("" if aid else number), ""
                if structured and not aid:
                    check("role" in part and "summary" in part, f"{ident} needs a role and summary")
                    role = plain(part["role"])
                    reason = plain(part.get("summary"))
                    check("children" in part or "split" not in part, "Only parents can have a split")
                    badge = f'{number}　{role}'
                    context = (f'<div class="context"><a href="#{route(path)}">↑ {parent_title}</a>'
                               f'<div>{reason}</div></div>')
                if aid:
                    aids.append(f'<a href="#{ident}">{head}</a>')
                    aid_links.append(f'<a data-child href="#{ident}">{head} ↗</a>')
                elif structured:
                    links.append(f'<a data-child href="#{ident}"><small>{badge} ↗</small><b>{head}</b>{summary}</a>')
                else:
                    links.append(f'<a data-child href="#{ident}"><small>{n:02}</small><div><b>{head}</b>{summary}</div>'
                                 '<i aria-hidden="true">↗</i></a>')
                idx = len(pages)
                pages.append("")
                child, subtree = ("","")
                if "children" in part:
                    child, subtree = branches(items(part["children"]),part,pos,parents+((ident,head),))
                if not aid:
                    label = f'<small>{badge}</small>' if structured else ''
                    note = f'<span class="purpose">{reason}</span>' if structured else ''
                    basis = '<div class="basis">'+plain(part["split"])+'</div>' if structured and subtree else ''
                    short = f' data-brief="{role}"' if structured else ''
                    outline.append(f'<li><a href="#{ident}" data-label="{head}" aria-label="{head}"{short}>'
                                   f'{label}{head}{note}</a>{basis}{subtree}</li>')
                trail = ''.join(f'<a href="#{anchor}">{label}</a> / '
                                for anchor,label in (("overview",overview),)+parents)
                crumbs = f'<div class="trail">{trail}<span aria-current="page">{head}</span></div>'
                body = ''.join(block(b) for b in part.get("body",[]))
                lead = figure(part["visual"]) if "visual" in part else ""
                custom = extension("section-"+ident[1:]+".html")
                up = f'<a href="#{route(path)}">↑ {tr("返回上层","Parent")}</a>'
                other = ""
                if n < len(parts):
                    other = f'<a href="#{route(path+(n+1,))}">{plain(parts[n]["title"])} →</a>'
                pages[idx] = (f'<article class="lensPage node" id="{ident}" tabindex="-1">'
                              + crumbs + f'<div class="number">{badge}</div><h2>{head}</h2>' + context
                              + key_text(part) + evidence(part) + lead + custom + supplement(part) + child
                              + f'<div class="depth">{body}</div><div class="turn">{up}{other}</div></article>')
            mark = '<div class="basis">'+split+'</div>' if structured else ''
            kind = 'branches logic' if structured else 'branches'
            return (mark + f'<div class="{kind}">'+''.join(links)+'</div>', '<ul>'+''.join(outline)+'</ul>')

        branches_html, outline = branches(sections,data)
        if structured and theme == "report" and not root_board and not root_body:
            roadmap, branches_html = branches_html, ""
        # Use one outline for both the folder menu and the current path.
        labels = [plain(label) for label in items(data["topic_path"])] if "topic_path" in data else [
            plain(label) for label in re.split(r"\s+[/／]\s+", data["topic"].strip())]
        if lesson and "topic_path" not in data:
            field = plain(lesson["field"])
            if re.fullmatch(re.escape(field) + r"\s+\d+", labels[-1]):
                labels[-1] = field
        if library_path:
            labels = [plain(library_path[-1][1])]
        if original:
            nav.append('<a href="#original">'+tr("原文","Original")+'</a>')
        if aid_links:
            branches_html += '<div class="aidLinks">'+' '.join(aid_links)+'</div>'
        aid_list = ''.join('<li>'+a+'</li>' for a in aids+nav)
        if aid_list:
            aid_list = '<div class="aidTitle">'+tr("阅读辅助","Reading tools")+'</div><ul>'+aid_list+'</ul>'
        prefix = ''.join('<span hidden class="prefix">'+label+'</span>' for label in labels[:-1])
        root = title.replace("\n",tr(""," ")) if structured else labels[-1]
        note = '<div class="basis">'+plain(data["split"])+'</div>' if structured else ''
        outline = (prefix + '<ul><li class="root"><a href="#overview" data-label="'+labels[-1]+'">'
                   + root + '</a>'+note+outline+'</li></ul>'+aid_list)
        name = tr("本文目录","Article") if library_path else tr("知识树","Map")
        tools = '<button class="folderToggle" aria-controls="atlas" aria-expanded="false">'+name+'</button>'
        folderbar = ('<div class="folderBar wrap" role="navigation" aria-label="'+tr("阅读路径","Reading path")+'">'
                     + '<div class="folderPath"></div><div class="atlas" id="atlas" aria-label="'+name+'" role="group" hidden>'
                     + outline + '</div></div>')
        if prefs:
            tools += prefs.replace(tr("按概念调整解释","Adjust explanations"),tr("偏好","Settings"))
            prefs = ""
        if glossary:
            extra = extra.replace('<section id="terms">','<section id="terms" class="lensPage node" tabindex="-1">')
        if original:
            extra = extra.replace('<section id="original">','<section id="original" class="lensPage node" tabindex="-1">')
        content = ('<div class="lensPage" id="overview" tabindex="-1">$intro'
                   + chart + branches_html + '</div>'+''.join(pages)+extra)
    elif single:
        support = chart + root_body + supplement(data) + extra
        content = '$intro'+root_board+('<article class="continuation">'+support+'</article>' if support else '')
    else:
        content = ('$intro'+root_board+'<div class="layout" id="reading"><nav><b>'+tr("阅读路线","Outline")+'</b>'
                   + ''.join(nav)+'</nav><article>'+chart+''.join(chapters)+extra+'</article></div>')
    if has_board or single:
        css += "\n" + load("logic.css")
    if has_board:
        js += "\n" + load("logic.js")
    if lesson is not None:
        css += "\n" + load("quiz.css")
        js += "\n;" + load("quiz.js")
    if design:
        css += "\n" + extension("style.css")
        js += "\n;" + extension("script.js")
    why = f'<p class="why">{rich(data["why"])}</p>' if not single or "why" in data else ""
    intro = (f'<div class="hero">{sky}<div class="intro"><div class="topic">{plain(data["topic"])}</div>'
             + f'<h1>{headline}</h1><p class="answer">{rich(data["answer"])}</p>'
             + f'{why}<div class="actions">{jump}{prefs}</div></div>{roadmap}{feature}</div>')
    if library_path:
        parts = [f'<a href="knowledge.html#{plain(key)}">{plain(label)}</a>' for key,label in library_path]
        network = ('<a class="openNetwork" href="knowledge-network.html#'+plain(library_path[-1][0])+'">'
                   + tr("知识网络","Network")+' ↗</a>')
        network += ('<a class="openSpatial" href="knowledge-3d.html#'+plain(library_path[-1][0])+'">'
                    + tr("3D 关系","3D graph")+' ↗</a>')
        folderbar = ('<div role="navigation" class="wrap subjectPath" aria-label="'+tr("知识体系","Subjects")+'">'
                     + '<span aria-hidden="true">／</span>'.join(parts) + network + '</div>' + folderbar)
        css += "\n" + load("subjects.css")
    layout = "tree wrap" if tree else "wrap"
    if single:
        layout = "single wrap" + (" withBoard" if root_board else "")
    modes = ('' if single else '<div class="modes"><button aria-pressed="false">'
             + tr("速读","Brief") + '</button><button aria-pressed="true">'
             + tr("精读","Full") + '</button></div>')
    return Template(load("page.html")).substitute(
        lang=tr('zh-CN','en'), title=title, scene=scene, theme=theme, original=original,
        content=content.replace("$intro",intro,1), tools=tools, folderbar=folderbar, tree=f' class="{layout}"',
        brand=tr("回答透镜","Answer Lens"), outline=tr("阅读路线","Outline"),
        modes=modes, back=tr("回到开头","Back to top"),
        close=tr('关闭','Close'), css=css, js=js)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--no-reader",action="store_true",help="Ignore synchronized reader signals")
    parser.add_argument("--profile", type=Path, help="Optional exported, domain-specific preferences")
    parser.add_argument("--theme",choices=THEMES)
    parser.add_argument("--scene",choices=["orbit","eclipse","still"])
    parser.add_argument("--design",type=Path,help="Local, trusted custom cover, styles and JS. Review before use.")
    parser.add_argument("--images",type=Path,help="Approved folder of local images for visual blocks")
    parser.add_argument("--backdrop",type=Path,help="Optional local cover image (JSON image_alt required except cosmos)")
    parser.add_argument("--library",type=Path,default=Path("learning"))
    parser.add_argument("--node",help="Link this local copy to a subject in the project knowledge index")
    args = parser.parse_args()
    try:
        check(args.output.suffix.lower()=='.html' and args.output.resolve()!=args.input.resolve(),
              "Provide a separate .html output")
        profile = json.loads(args.profile.read_text(encoding="utf-8")) if args.profile else None
        from catalog import INDEX_NAMES
        check(args.output.name.lower() not in INDEX_NAMES, "Reserved library index name")
        library_path = None
        if args.node:
            from catalog import trail
            library_path = trail(args.library,args.node)
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if args.node and profile is None and not args.no_reader:
            from sync import profile as reader_profile
            profile = reader_profile(args.library,data)
        page = build(data, profile, args.theme, args.scene,
                     args.backdrop,args.design,args.images,library_path)
        from readback import warn
        warn(page)
        args.output.write_text(page, encoding="utf-8")
        print(args.output)
    except (KeyError, TypeError, ValueError, AttributeError, OSError, OverflowError) as exc:
        parser.error(f"{type(exc).__name__}: {exc}")
