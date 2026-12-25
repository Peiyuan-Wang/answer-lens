"""Always visible evidence for a page. Uses render's text escaping and term links."""
from html import escape


def require(cond, message):
    if not cond:
        raise ValueError(message)


def label(s):
    require(isinstance(s, str) and s.strip(), 'Expected a nonempty text label')
    return escape(s)


def unique(labels):
    names = [label(x).strip().casefold() for x in labels]
    require(len(set(names)) == len(names), 'Give each object or criterion a distinct label within its group')


def matrix(panel, rich):
    head, *rows = panel['items']
    require(isinstance(head, list) and len(head) > 1 and rows, 'Include column headings and data rows')
    unique(head)
    require(all(isinstance(row, list) and len(row) == len(head) for row in rows),
            'Use the same criteria for each row')
    groups = panel.get('groups')
    if 'groups' in panel:
        require(isinstance(groups, list) and groups and all(
            isinstance(pair, list) and len(pair) == 2 and type(pair[1]) is int and pair[1] > 0
            for pair in groups), 'Groups need a name and a positive row count')
        unique([name for name, _ in groups])
        require(sum(size for _, size in groups) == len(rows), 'Groups must cover every data row exactly once')
    else:
        groups = [(None, len(rows))]
    title = label(panel['title'])
    html = [f'<div class="matrixPort" role="region" aria-label="{title}" tabindex="0">',
            f'<table aria-label="{title}"><thead><tr>']
    html.extend(f'<th scope="col">{label(name)}</th>' for name in head)
    html.append('</tr></thead>')
    start = 0
    for name, size in groups:
        subset = rows[start:start+size]
        start += size
        unique([row[0] for row in subset])
        html.append('<tbody>')
        if name is not None:
            html.append(f'<tr><th scope="rowgroup" colspan="{len(head)}"><span>{label(name)}</span></th></tr>')
        for row in subset:
            html.append(f'<tr><th scope="row">{rich(row[0])}</th>')
            html.extend(f'<td>{rich(value)}</td>' for value in row[1:])
            html.append('</tr>')
        html.append('</tbody>')
    return ''.join(html) + '</table></div>'


def branches(panel, rich):
    rows, kind = panel['items'], panel['type']
    require(all(isinstance(pair, list) and len(pair) == 2 for pair in rows), 'Use [label, detail] pairs')
    if kind != 'flow':
        unique([name for name, _ in rows])
    if kind == 'mindmap':
        out = ['<div class="logicMap"><div class="logicRoot">'+rich(panel['root'])+'</div><ul>']
        for name, children in rows:
            require(isinstance(children, list) and children, 'Each branch needs at least one leaf')
            out.append('<li><div>'+rich(name)+'</div><ul>')
            out.extend('<li>'+rich(item)+'</li>' for item in children)
            out.append('</ul></li>')
        return ''.join(out) + '</ul></div>'
    tag = 'ol' if kind == 'flow' else 'ul'
    # A parallel framework has no implied sequence or arrows.
    many = ' vertical' if kind == 'flow' and len(rows) > 4 else ''
    return (f'<{tag} class="logicSteps {kind}{many}">' +
            ''.join(f'<li><div>{rich(a)}</div><div>{rich(b)}</div></li>' for a,b in rows) +
            f'</{tag}>')


def board(panels, rich):
    require(isinstance(panels, list) and panels, 'board needs at least one visible figure')
    out = ['<div class="evidenceBoard">']
    for p in panels:
        require(isinstance(p, dict), 'Expected a figure object')
        kind = p.get('type')
        require(kind in ('matrix','mindmap','flow','frame'), 'Use matrix, mindmap, flow or frame in board')
        allowed = {'type','title','items','caption'}
        if kind == 'matrix':
            allowed.add('groups')
        if kind == 'mindmap':
            allowed.add('root')
        require(set(p) <= allowed, 'Unexpected board field. Use visual for interactive views or targets')
        require(isinstance(p.get('items'), list) and len(p['items']) >= 2, 'A figure needs related items')
        title = label(p['title'])
        body = matrix(p, rich) if kind == 'matrix' else branches(p, rich)
        out.append(f'<figure class="logicPanel"><figcaption>{title}</figcaption>{body}'
                   f'<div class="caption">{rich(p["caption"])}</div></figure>')
    return ''.join(out)+'</div>'
