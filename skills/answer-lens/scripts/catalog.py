"""Build a project-local subject index. The private lesson ledger stays off the page."""
from pathlib import Path
from html.parser import HTMLParser
import argparse
import json
import re
from urllib.parse import urlsplit, quote

ASSETS = Path(__file__).resolve().parent.parent/'assets'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    require(isinstance(value,str) and value.strip(), 'Expected non-empty text')
    return value.strip()


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


INDEX_NAMES = ('knowledge.html','knowledge-network.html','knowledge-3d.html')


def check_destinations(directory):
    """Refuse to replace an existing unrelated file when upgrading old libraries."""
    for name in INDEX_NAMES:
        dst=directory/name
        require(not dst.is_symlink() and (not dst.exists() or dst.is_file()),'Invalid output: '+name)
        if name==INDEX_NAMES[2] and dst.exists():
            with dst.open('rb') as f:
                require(b'<meta name="generator" content="Answer Lens 3D">' in f.read(1024),
                        'knowledge-3d.html already exists and is not a generated index. Use another directory.')


def attach_relations(library,nodes):
    """Optional project annotations. Never copy arbitrary ledger fields into the network."""
    path = library/'relations.json'
    raw = read(path) if path.exists() else {}
    require(isinstance(raw,dict) and isinstance(raw.get('links',[]),list),'Expected a relations object and a links list')
    start = raw.get('start','home')
    require(start in nodes,'Unknown network starting point')
    nodes['home']['start'] = start
    for key,label in raw.get('short',{}).items():
        require(key in nodes,'Unknown abbreviated subject: '+key)
        nodes[key]['short'] = text(label)
    seen = set()
    for row in raw.get('links',[]):
        a,b = row['left'],row['right']
        require(a in nodes and b in nodes and a!=b, 'Invalid network endpoints')
        pair = frozenset((a,b))
        require(pair not in seen,'Duplicate relation: '+a+' / '+b)
        seen.add(pair)
        suggested = row.get('suggested',False)
        require(type(suggested) is bool,'Use a boolean for suggested')
        require(not suggested or (a not in nodes[b]['related'] and b not in nodes[a]['related']),
                'Existing relation cannot also be a suggestion: '+a+' / '+b)
        examples = row.get('examples',[])
        require(isinstance(examples,list),'Examples must be a list')
        for src,dst,field in ((a,b,'type'),(b,a,'reverse')):
            label = text(row.get(field,row['type']))
            require(len(label)<=4,'Use a short relation label, up to four characters')
            edge = dict(to=dst,label=label,head=text(row['question']),why=text(row['why']),
                        extra=[text(x) for x in examples],kind='test' if suggested else 'semantic')
            nodes[src].setdefault('edges',[]).append(edge)
            if not suggested:
                nodes[src]['related'].setdefault(dst,edge['why'])
    # Existing free-text links also work without a relations file.
    for key,n in nodes.items():
        for dst,why in n['related'].items():
            if frozenset((key,dst)) in seen:
                continue
            for src,target in ((key,dst),(dst,key)):
                node = nodes[src]
                node.setdefault('edges',[]).append(dict(to=target,label='关联',head='两者有什么联系？',
                    why=node['related'].get(target,why),extra=[],kind='semantic'))
            seen.add(frozenset((key,dst)))


def subjects(library):
    raw = read(library/'taxonomy.json')
    nodes = {}
    for item in raw['nodes']:
        key = text(item['id'])
        require(re.fullmatch('[a-z][a-z0-9-]*',key) and key not in nodes, 'Invalid or duplicate ID: '+key)
        parent = item['parent']
        require((parent is None) == (key=='home'), 'Only home can be the root')
        aliases = item.get('aliases',[])
        require(isinstance(aliases,list), 'Invalid aliases: '+key)
        row = dict(id=key,parent=parent,title=text(item['title']),question=text(item['question']),
                   aliases=[text(s) for s in aliases],children=[],articles=[],related={})
        if 'source' in item:
            label,url = item['source']
            parsed = urlsplit(text(url))
            require(parsed.scheme=='https' and parsed.hostname,'Use a public HTTPS reference')
            row['source'] = [text(label),url]
        if 'basis' in item:
            row['basis'] = text(item['basis'])
        row['related'] = {ref:text(why) for ref,why in item.get('related',{}).items()}
        nodes[key] = row
    require('home' in nodes, 'Missing home')
    names = set()
    for key,row in nodes.items():
        parent = row['parent']
        if parent is not None:
            require(parent in nodes, 'Unknown parent: '+key)
            nodes[parent]['children'].append(key)
        for ref in row['related']:
            require(ref in nodes and ref!=key,'Invalid cross-reference: '+key)
        name = (parent, row['title'].casefold())
        require(name not in names,'Duplicate sibling: '+row['title'])
        names.add(name)
        visited = set()
        cursor = key
        while cursor is not None:
            require(cursor in nodes and cursor not in visited, 'Cycle or broken path: '+key)
            visited.add(cursor)
            cursor = nodes[cursor]['parent']
    for row in nodes.values():
        if row['children']:
            require('basis' in row,'Explain how children are grouped: '+row['id'])
    attach_relations(library,nodes)
    return nodes,raw.get('placements',{})


def trail(library, key):
    nodes,_ = subjects(library)
    require(key in nodes and key!='home','Unknown subject: '+str(key))
    path = []
    while key:
        row = nodes[key]
        path.append((key,row['title']))
        key = row['parent']
    return path[::-1]


class PageTitle(HTMLParser):
    reading = False
    value = ''

    def handle_starttag(self,tag,attrs):
        self.reading = tag=='title'

    def handle_endtag(self,tag):
        self.reading = False

    def handle_data(self,data):
        if self.reading:
            self.value += data


def index(library, records, directory, pending=None):
    nodes, placements = subjects(library)
    seen, files = set(), set()
    for record in records:
        uid = text(record['id'])
        require(uid not in seen,'Duplicate article: '+uid)
        seen.add(uid)
        key = placements.get(uid,record.get('node'))
        require(key in nodes and key!='home','Assign article to one subject: '+uid)
        name = text(record['file'])
        require(name==Path(name).name and '\\' not in name and name.lower().endswith('.html')
                and name.lower() not in INDEX_NAMES and name.casefold() not in files,'Invalid or duplicate file: '+name)
        files.add(name.casefold())
        path = directory/name
        require(name==pending or (path.is_file() and not path.is_symlink()),'Missing local article: '+name)
        title = text(record['title'])
        if name!=pending:
            parsed=PageTitle()
            parsed.feed(path.read_text(encoding='utf8').split('</head>',1)[0])
            title=parsed.value.removesuffix(' · 回答透镜').removesuffix(' · Answer Lens').strip() or title
        title=re.sub(r'(?<=[一-龥，。！？])\n(?=[一-龥])','',title).replace('\n',' ')
        nodes[key]['articles'].append([title,quote(name)])
    require(not set(placements)-seen, 'Stale article IDs in placements: '+str(set(placements)-seen))
    sources = library/'sources.json'
    if sources.exists():
        require(not sources.is_symlink(), 'Unexpected sources symlink')
        for source in read(sources):
            if source.get('superseded'):
                continue
            for note in source['notes']:
                key = note['node']
                require(key in nodes and key!='home','Unknown note subject: '+str(key))
                excerpt = [text(source['title']),text(note['where']),text(note['point'])]
                notes = nodes[key].setdefault('notes',[])
                if excerpt not in notes:
                    notes.append(excerpt)
    return nodes


def embed(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')


def page(nodes):
    rows = [{k:v for k,v in node.items() if k not in ('edges','start','short')} for node in nodes.values()]
    return (ASSETS/'catalog.html').read_text(encoding='utf8').replace('/*SUBJECTS*/',embed(rows))


def pages(nodes):
    network = {k:{field:v for field,v in n.items() if field!='notes'} for k,n in nodes.items()}
    for key,n in nodes.items():
        if n.get('notes'):
            network[key]['noteCount'] = len(n['notes'])
    data = embed(network)
    graph = (ASSETS/'network.html').read_text(encoding='utf8').replace('/*DATA*/',data)
    spatial = (ASSETS/'network3d.html').read_text(encoding='utf8').replace('/*DATA*/',data)
    return {INDEX_NAMES[0]:page(nodes), INDEX_NAMES[1]:graph, INDEX_NAMES[2]:spatial}


def publish(directory,documents):
    import tempfile,os
    check_destinations(directory)
    directory.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        for name in INDEX_NAMES:
            dest=directory/name
            require(not dest.is_symlink() and (not dest.exists() or dest.is_file()),'Invalid output: '+name)
            staged=Path(tmp)/name
            staged.write_text(documents[name],encoding='utf8')
            staged.chmod(0o600)
        for name in INDEX_NAMES:
            os.replace(Path(tmp)/name,directory/name)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library',type=Path,default=Path('learning'))
    parser.add_argument('--directory',type=Path,default=Path('outputs'))
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    try:
        path = args.library/'history.json'
        records = read(path) if path.exists() else []
        rows = index(args.library,records,args.directory)
        gaps = [n['id'] for n in rows.values() if not n['articles'] and not n['children']]
        print(f'{len(rows)-1} subjects, {len(records)} articles, {len(gaps)} empty leaves')
        print('Gaps:',', '.join(gaps))
        check_destinations(args.directory)
        if not args.check:
            publish(args.directory,pages(rows))
            for name in INDEX_NAMES:
                print(args.directory/name)
    except (KeyError,TypeError,ValueError,AttributeError,OSError) as error:
        parser.error(str(error))
