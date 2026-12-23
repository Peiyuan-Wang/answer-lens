"""Static checks for a portable Answer Lens HTML file, no dependencies."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import argparse
import sys


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = Counter()
        self.count = Counter()
        self.links = []
        self.pages = set()
        self.branches = set()
        self.errors = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if 'lensPage' in d.get('class','').split():
            self.pages.add(d.get('id',''))
        if tag=='img' and not d.get('alt','').strip():
            self.errors.append('Missing image description')
        if d.get('id'):
            self.ids[d['id']] += 1
        self.count[tag] += 1
        if tag == 'a' and d.get('href', '').startswith('#'):
            self.links.append(d['href'][1:])
            if 'data-child' in d:
                self.branches.add(d['href'][1:])
        if tag == 'select' and 'data-id' in d:
            self.links.append(d['data-id'])
        if 'src' in d and not d['src'].startswith('data:'):
            self.errors.append('External asset: '+d['src'])
        if tag == 'link' and d.get('rel') == 'stylesheet':
            self.errors.append('External stylesheet')
        if tag == 'input' and d.get('type') == 'range':
            if not d.get('aria-label') or int(d['max']) <= int(d['min']):
                self.errors.append('Invalid slider')
            self.count['sliders'] += 1
        if tag == 'body':
            self.theme = d.get('class','')
            self.scene = d.get('data-scene','')

    def finish(self):
        self.close()
        self.errors.extend('Duplicate id '+k for k,n in self.ids.items() if n>1)
        self.errors.extend('Missing anchor '+k for k in sorted(set(self.links)-self.ids.keys()))
        if self.pages:
            normal = self.pages - {'overview','terms','original'}
            if 'overview' not in self.pages or not normal or normal != self.branches:
                self.errors.append('Check overview and child links')
            for node in normal:
                if '-' in node and node.rsplit('-',1)[0] not in normal:
                    self.errors.append('Missing parent of '+node)
        for key in ('h1','main','script','style'):
            if self.count[key] != 1:
                self.errors.append('Expected exactly one '+key)
        if getattr(self,'theme','') == 'cosmos' and not self.count['canvas']:
            self.errors.append('Missing sky canvas')
        return self.errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages', nargs='+', type=Path)
    failed = False
    for path in parser.parse_args().pages:
        report = Audit()
        report.feed(path.read_text(encoding='utf8'))
        problems = report.finish()
        if problems:
            print(path, *problems, sep=' | ', file=sys.stderr)
            failed = True
        else:
            print(f"{path.name} OK | {report.theme} | {report.count['figure']} figures | {report.count['sliders']} sliders | {len(report.links)} targets")
    sys.exit(int(failed))
