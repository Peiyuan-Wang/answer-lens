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


def build(data, profile=None, theme=None, scene=None, backdrop=None):
    theme = theme or data.get("theme","cosmos")
    scene = scene or data.get("scene","orbit")
    check(theme in ("cosmos","paper"),"Theme must be cosmos or paper")
    check(scene in ("orbit","eclipse","still"),"Scene must be orbit, eclipse or still")
    space = theme == "cosmos"
    art = ""
    if backdrop:
        check(space, "Use --backdrop with cosmos")
        raw = Path(backdrop).read_bytes()
        kind = next((fmt for sig,fmt in [(b"\xff\xd8\xff","jpeg"),(b"\x89PNG\r\n\x1a\n","png"),(b"RIFF","webp")] if raw.startswith(sig)),None)
        check(kind and (kind!="webp" or raw[8:12]==b"WEBP") and len(raw)<=8*1024*1024,
              "Use a PNG, JPEG or WebP image up to 8 MiB")
        art = 'style="--art:url(data:image/'+kind+';base64,'+b64encode(raw).decode('ascii')+')"'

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
        rows = items(d["items"])
        if kind == "flow":
            return '<ol class="flow">' + ''.join(f'<li>{rich(r)}</li>' for r in rows) + '</ol>'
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

    nav, chapters = [], []
    for n, part in enumerate(items(data["sections"]), 1):
        head = plain(part["title"])
        nav.append(f'<a href="#s{n}"><small>{n:02}</small>{head}</a>')
        body = ''.join(block(b) for b in part.get("body", []))
        key = f'<p>{rich(part["key"])}</p>'
        if "if_known" in part:
            term, text = items(part["if_known"])
            check(term in glossary, f"Undefined prerequisite: {term}")
            key = (f'<div class="adaptive" data-id="{glossary[term][0]}">{key}'
                   f'<p hidden>{rich(text)}</p></div>')
        chapters.append(f'<section id="s{n}"><h2>{head}</h2>{key}'
                        f'<div class="depth">{body}</div></section>')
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
    if space and '\n' in title:
        first,last=title.split('\n',1)
        headline = first+'<br><em>'+last+'</em>'
    elif space:
        headline = re.sub(r'([0-9]+(?:\.[0-9]+)?%?)',r'<em>\1</em>',title,count=1)
    visual = figure(data["visual"]) if "visual" in data else ""
    load = lambda name: (ASSETS/name).read_text(encoding="utf8")
    sky = ''
    if space:
        sky = (f'<div class="sky" {art}><canvas aria-hidden="true"></canvas></div>'
               + ('<div class="orbitControl"><button class="motion" aria-pressed="false">'
                  + tr("暂停星轨","Pause orbit")+'</button><span>'+tr("左右拖动星球","Drag to rotate")+'</span></div>'
                  if scene!="still" else ''))
    return Template((ASSETS/"page.html").read_text(encoding="utf8")).substitute(
        lang=tr('zh-CN','en'), title=plain(data["title"]), topic=plain(data["topic"]),
        answer=rich(data["answer"]), why=rich(data["why"]), hero=visual if not space else '',
        sky=sky, scene=scene, theme=theme, headline=headline, chart=visual if space else '',
        jump=('<a class="jump" href="#reading">'+(tr("探索图解","Explore") if visual else tr("开始阅读","Read"))+' <span>↓</span></a>') if space else '',
        nav=''.join(nav), chapters=''.join(chapters), extra=extra, original=original, prefs=prefs,
        brand=tr("回答透镜","Answer Lens"), outline=tr("阅读路线","Outline"),
        brief=tr("速读","Brief"), full=tr("精读","Full"), back=tr("回到开头","Back to top"),
        close=tr('关闭','Close'), css=load("style.css")+(load("cosmos.css") if space else ""),
        js=load("reader.js")+("\n;"+load("orbit.js") if space else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--profile", type=Path, help="Optional exported, domain-specific preferences")
    parser.add_argument("--theme",choices=["cosmos","paper"])
    parser.add_argument("--scene",choices=["orbit","eclipse","still"])
    parser.add_argument("--backdrop",type=Path,help="Optional local background image for cosmos")
    args = parser.parse_args()
    try:
        check(args.output.suffix.lower()=='.html' and args.output.resolve()!=args.input.resolve(),
              "Provide a separate .html output")
        profile = json.loads(args.profile.read_text(encoding="utf-8")) if args.profile else None
        page = build(json.loads(args.input.read_text(encoding="utf-8")), profile, args.theme, args.scene, args.backdrop)
        args.output.write_text(page, encoding="utf-8")
        print(args.output)
    except (KeyError, TypeError, ValueError, AttributeError, OSError, OverflowError) as exc:
        parser.error(f"{type(exc).__name__}: {exc}")
