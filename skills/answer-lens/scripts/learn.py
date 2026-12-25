"""Build a daily lesson and manage its project-local history. Python 3.9+."""
from datetime import date
from pathlib import Path
import argparse
import json
import re
import unicodedata
import tempfile
import os
import sys

from render import build, check, lesson_metadata
from audit import Audit
import catalog


def norm(value):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',value).casefold())


def keys(record):
    return {norm(v) for v in [record['id'],record['concept'],record.get('title','')]+record['aliases']} - {''}


def check_new(history, record, day):
    for old in history:
        if day and old.get('day')==day:
            raise ValueError('Already issued today: '+old['id'])
        if keys(old) & keys(record):
            raise ValueError('Topic overlaps '+old['id'])


def score(record, answers, hints):
    check(re.fullmatch('[01?]{3}',hints) and len(answers)==3 and
          all(a in 'ABCDE'[:size] for a,size in zip(answers,record['sizes'])), 'Invalid answer or hint code')
    correct = [a==b for a,b in zip(answers,record['answers'])]
    independent = sum(ok and h=='0' for ok,h in zip(correct,hints))
    delta = 1 if independent==3 else (-1 if sum(correct)<2 else 0)
    return dict(answers=answers,hints=hints,correct=correct,independent=independent if "?" not in hints else None,
                next_level=max(1,min(3,record['level']+delta)))


def save(path,history):
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False,encoding='utf8') as out:
        json.dump(history,out,ensure_ascii=False,indent=2)
        out.write('\n')
    os.replace(out.name,path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library',type=Path,default=Path('learning'))
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('status')
    for action in ('preview','issue'):
        p=sub.add_parser(action)
        p.add_argument('input',type=Path)
        p.add_argument('output',type=Path)
        p.add_argument('--no-reader',action='store_true',help='Ignore synchronized reader signals')
        p.add_argument('--node',help='Stable node ID from taxonomy.json for a local article')
        for name in ('design','profile','images','backdrop'):
            p.add_argument('--'+name,type=Path)
        if action=='issue':
            p.add_argument('--daily',action='store_true')
    p=sub.add_parser('answer')
    p.add_argument('id')
    p.add_argument('answers')
    p.add_argument('hints',nargs='?',default='???')
    args=parser.parse_args()
    path=args.library/'history.json'
    history=json.loads(path.read_text(encoding='utf8')) if path.exists() else []
    check(isinstance(history,list),'Invalid history')
    if args.command=='status':
        levels={r['field']:r['first']['next_level'] for r in history if 'first' in r}
        brief=[{k:v for k,v in r.items() if k not in ('answers','sizes','sources')} for r in history]
        print(json.dumps(dict(history=brief,suggested_levels=levels),ensure_ascii=False,indent=2))
        return
    if args.command=='answer':
        old=next((r for r in history if r['id']==args.id and 'answers' in r),None)
        check(old is not None, 'Unknown lesson')
        result=score(old,args.answers.upper(),args.hints)
        if 'first' not in old:
            old['first']=result
            save(path,history)
        print(json.dumps(dict(first=old['first'],current=result,key=old['answers']),ensure_ascii=False))
        return
    daily=getattr(args,'daily',False)
    today=date.today().isoformat()
    data=json.loads(args.input.read_text(encoding='utf8'))
    record=lesson_metadata(data)
    check_new(history,record,today if daily else None)
    profile=json.loads(args.profile.read_text(encoding='utf8')) if args.profile else None
    library_path=catalog.trail(args.library,args.node) if args.node else None
    if library_path:
        record['node']=args.node
        if profile is None and not args.no_reader:
            from sync import profile as reader_profile
            profile=reader_profile(args.library,data)
    check(args.output.name.lower() not in catalog.INDEX_NAMES,'Reserved library index name')
    html=build(data,profile=profile,design=args.design,images=args.images,backdrop=args.backdrop,
               library_path=library_path)
    report=Audit()
    report.feed(html)
    errors=report.finish()
    check(not errors,str(errors))
    from readback import warn
    warn(html)
    check(args.output.suffix.lower()=='.html' and args.output.resolve()!=args.input.resolve(), 'Use a separate HTML output')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.command=='issue':
        path.parent.mkdir(parents=True,exist_ok=True)
        record.update(day=today,file=args.output.name)
        if library_path:
            rows=catalog.index(args.library,history+[record],args.output.parent,pending=args.output.name)
            catalog.check_destinations(args.output.parent)
            documents=catalog.pages(rows)
        with args.output.open('x',encoding='utf8') as out:
            out.write(html)
        history.append(record)
        save(path,history)
        if library_path:
            catalog.publish(args.output.parent,documents)
    else:
        check(not any(r.get('file')==args.output.name for r in history),'Preview into a separate file')
        args.output.write_text(html,encoding='utf8')
    print(args.output)


if __name__=='__main__':
    try:
        main()
    except (KeyError,TypeError,ValueError,AttributeError,OSError,OverflowError) as exc:
        sys.exit(f'{type(exc).__name__}: {exc}')
