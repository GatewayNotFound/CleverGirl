import argparse
import difflib
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path
from .sources import lookup
from .files import local, export

MENU = {
    'domain':'Domain / TLD registry', 'ip':'Public IP / registry', 'asn':'AS number / registry',
    'org':'Legal name / GLEIF', 'lei':'Exact LEI / GLEIF', 'ror':'Research institution / ROR',
    'country':'Country code / World Bank', 'file':'Local file / HTML metadata',
    'history':'Recent records or ID (optional)', 'search':'Find text in case',
    'note':'ID and note', 'compare':'Two record IDs', 'export':'Latest report filename',
    'report':'Full case filename', 'cases':'List cases', 'use':'Switch case', 'delete':'ID and DELETE',
    'links':'Repeated identifiers in case'
}
ERRORS = (OSError,ValueError,KeyError,TypeError,IndexError,sqlite3.Error,HTTPException,ImportError)


def clean(text):
    return ''.join(c if c.isprintable() or c=='\n' else '?' for c in str(text))


def connect(home):
    home.mkdir(mode=0o700,parents=True,exist_ok=True)
    db = sqlite3.connect(home/'records.db')
    with db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS history(payload TEXT)')
        columns = {r[1] for r in db.execute('pragma table_info(history)')}
        if 'project' not in columns:
            db.execute("ALTER TABLE history ADD COLUMN project TEXT DEFAULT 'default'")
            db.execute("ALTER TABLE history ADD COLUMN note TEXT DEFAULT ''")
        if 'id' not in columns:
            db.execute('CREATE TABLE records(id INTEGER PRIMARY KEY AUTOINCREMENT,payload TEXT,project TEXT,note TEXT)')
            db.execute('INSERT INTO records SELECT rowid,payload,project,note FROM history')
            db.execute('DROP TABLE history')
            db.execute('ALTER TABLE records RENAME TO history')
        db.execute('CREATE INDEX IF NOT EXISTS projects ON history(project,id)')
    return db


def records(db, case, key=None):
    sql = 'SELECT id,payload,note FROM history WHERE project=?'
    args = [case]
    if key:
        sql += ' AND id=?'
        args.append(int(key))
    for i,p,n in db.execute(sql+' ORDER BY id DESC',args):
        yield dict(id=i,case=case,**json.loads(p),note=n)


def one(db,case,key=None):
    result = next(records(db,case,key),None)
    if not result: raise ValueError('No matching record in this case')
    return result


def pretty(data):
    return json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)


def run(db,case,action,value):
    value = value.strip()
    if action not in ('cases','history','links') and not value:
        raise ValueError('Missing input: '+MENU[action])
    if action == 'links':
        groups = {}
        for r in records(db,case):
            for row in r['results']:
                for k in ('LEI','ROR','sha256','registry service'):
                    if row.get(k): groups.setdefault((k,row[k]),set()).add(r['id'])
        repeated = [{'field':k,'value':v,'records':sorted(ids)} for (k,v),ids in groups.items() if len(ids)>1]
        print(clean(pretty(repeated)) if repeated else 'No repeated identifiers.')
    elif action == 'cases':
        for name,n in db.execute('SELECT project,count(*) FROM history GROUP BY project'):
            print(clean(name),n)
    elif action == 'history' and value:
        print(clean(pretty(one(db,case,value))))
    elif action in ('history','search'):
        count = 0
        for r in records(db,case):
            if value.casefold() not in pretty(r).casefold(): continue
            print(clean(f"#{r['id']}  {r['utc']}  {r['kind']:8} {r['query']}  {r['note'][:60]}"))
            count += 1
            if count == 50: break
        if not count: print('No records found.')
    elif action in ('note','delete','compare'):
        a,b = value.split(maxsplit=1)
        first = one(db,case,a)
        if action == 'compare':
            second = one(db,case,b)
            lines = [pretty(r['results']).splitlines() for r in (first,second)]
            diff = difflib.unified_diff(*lines,fromfile='#'+a,tofile='#'+b,lineterm='')
            print(clean('\n'.join(diff)) or 'Identical results.')
        elif action == 'delete':
            if b != 'DELETE': raise ValueError('Use: delete ID DELETE')
            with db: db.execute('DELETE FROM history WHERE id=?',(first['id'],))
            print('Deleted #'+a)
        else:
            if len(b)>1000 or not b.isprintable(): raise ValueError('Use up to 1000 printable characters')
            with db: db.execute('UPDATE history SET note=? WHERE id=?',(b,first['id']))
            print('Updated #'+a)
    elif action in ('export','report'):
        data = one(db,case) if action=='export' else list(records(db,case))
        if not data: raise ValueError('Empty case')
        export(data,Path(value).expanduser())
        print('Saved:',clean(value))
    else:
        if action == 'file':
            url,rows = local(value)
            value = Path(value).name
        else:
            url,rows = lookup(action,value)
        data = dict(utc=datetime.now(timezone.utc).isoformat(timespec='seconds'),kind=action,query=value,source=url,results=rows)
        with db:
            cur = db.execute("INSERT INTO history(payload,project,note) VALUES (?,?, '')",(json.dumps(data),case))
        print(clean(pretty(dict(id=cur.lastrowid,case=case,**data))))
        if not rows: print('No matching record in this source.')


def validate(case):
    if not case.strip() or len(case)>60 or not case.isprintable(): raise ValueError('Invalid case name')
    return case.strip()


def main():
    p = argparse.ArgumentParser(description='Clever Girl | Public records and local case files',formatter_class=argparse.RawDescriptionHelpFormatter,epilog='\n'.join(f'{k:10} {v}' for k,v in MENU.items() if k!='use'))
    p.add_argument('--version',action='version',version='Clever Girl OSINT 2.0.0')
    p.add_argument('--case',default='default')
    p.add_argument('action',nargs='?',choices=[k for k in MENU if k!='use'])
    p.add_argument('value',nargs='*')
    args = p.parse_args()
    try:
        case = validate(args.case)
        db = connect(Path(os.environ.get('CLEVERGIRL_HOME',Path.home()/'.local/share/clevergirl-osint')))
        if args.action:
            run(db,case,args.action,' '.join(args.value))
            return 0
        color = sys.stdout.isatty() and 'NO_COLOR' not in os.environ
        pink,end = ('\033[1;38;5;205;48;5;232m','\033[0m') if color else ('','')
        while True:
            try:
                print(pink+'\n  ◆  C L E V E R   G I R L   /   OSINT 2.0  '+end)
                print('  CASE  /  '+case)
                for i,(key,label) in enumerate(MENU.items(),1):
                    if i in (1,9,13): print()
                    print(f'{pink}  {i:02}{end}  {label}')
                print('  00  Exit')
                n = int(input(pink+'  cg › '+end))
                if not n: return 0
                if not 1<=n<=len(MENU): continue
                action = list(MENU)[n-1]
                value = '' if action in ('cases','links') else input(MENU[action]+': ')
                if action=='use': case = validate(value)
                else: run(db,case,action,value)
            except ERRORS as e: print('Error:',clean(e))
    except (KeyboardInterrupt,EOFError): return 130
    except ERRORS as e:
        print('Error:',clean(e),file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
