"""FL122. Link exact withheld marks to the #3324 and #4920 comparison."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import later
from support import load_inputs

PARENT = '17a427defdd6b1d084c02b253203027dbef7eb91:experiments/coda-in-progress/'
PINS = {'inputs':'c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0',
        'results/transfer_cases':'ab93dc04d52bed63090f18b2d3776f7adb21125bbd3bac15362b12ee8881fa21',
        'results/sound_order':'4a9fe7c8a34a1b9a450f8bdd0a2ef8b81a730bda5b36643196adc303adabc617'}


def table(name):
    raw = subprocess.check_output(['git','show',PARENT+name+'.tsv'])
    assert sha256(raw).hexdigest()==PINS[name]
    return list(csv.DictReader(raw.decode().splitlines(),delimiter='\t'))


def vote(values):
    if len(values)!=2 or None in values:
        return 'missing'
    if min(values)>0:
        return 'listed'
    if max(values)<0:
        return 'rival'
    return 'mixed'


def earlier(rows,root):
    books = {Path(v['path']).stem:v for v in table('inputs')
             if v['path'].startswith('S04/') and v['path'].endswith('.xls')}
    names = sorted(books,key=lambda v:books[v]['path'])
    for name in {r.rec for r in rows}:
        v = books[name]
        assert sha256((root/v['path']).read_bytes()).hexdigest()==v['sha256']
    ids = {i:10000*(names.index(r.rec)+1)+r.line for i,r in enumerate(rows)}
    refs = {i:r for i,r in zip(ids.values(),rows)}
    assert len(refs)==len(rows)
    old = set()
    matched = set()
    delta = {}
    for v in table('results/transfer_cases'):
        if v['panel']!='core_wearer':
            continue
        c,k,b = key = int(v['C']),int(v['k'])+1,int(v['B'])
        for row,rank in ((c,k),(b,1)):
            file_id,line = divmod(row,10000)
            r = refs[row]
            assert names[file_id-1]==r.rec==v['name'] and r.line==line
            assert 1<=rank<=len(r.clicks)
        assert refs[c].focal==1 and refs[b].focal==0
        assert key not in old
        old.add(key)
        if v['controls']:
            matched.add(key)
            delta[key] = D(v['delta'])
    assert len(matched)==12 and round(sum(delta.values())/12,2)==D('24.83')
    cells = defaultdict(dict)
    for v in table('results/sound_order'):
        if v['source']!='May' or v['phone']!='0':
            continue
        c,k,b,j,g,w = [int(v[x]) for x in ('C','k','B','j','guard','width')]
        assert (c,k,b) in old and j==1 and w in (30,75) and g in (0,9,12)
        for marker,column in [((c,k,b),'C_margin'),((b,j,c),'B_margin')]:
            cell = cells[marker,g]
            assert w not in cell
            cell[w] = D(v[column]) if v['status']=='ok' and v[column] else None
    checks = {(mark,g):vote(list(v.values())) for (mark,g),v in cells.items()}
    print('earlier core / matched / distinct clip count',len(old),len(matched),
          len({refs[c].rec for c,_,_ in matched}))
    for g in (0,9,12):
        count = Counter()
        for c,k,b in matched:
            pair = [checks.get((m,g),'missing') for m in ((c,k,b),(b,1,c))]
            count[tuple(pair)] += 1
        free = sum(v for p,v in count.items() if all(x in ('missing','mixed') for x in p))
        print('earlier guard, free pairs and cells',g,free,sorted(count.items()))
        if g:
            assert free==7 and count['listed','listed']==5
    return ids,refs,old,matched,checks


def main(args):
    if len(args)==6:
        sys.path.insert(0,args[5])
    s,_,_ = load_inputs(args[:3])
    root = Path(args[3])
    rows = later.sheets(root,Path(args[4]))
    clips,bad = later.convert(s,rows)
    ids,refs,old,matched,checks = earlier(rows,root)
    panel = []
    for name in sorted(clips):
        for r in s.opportunities([clips[name]],set(),bad):
            if r.y is None:
                continue
            b,a = ids[r.b],ids[r.a]
            assert refs[b].focal==1 and refs[a].focal==0
            key = name,refs[b].line,refs[a].line
            issue = (b,r.k,a)
            sign = [(a,j,b) for j in range(r.h-2,r.h+1)]
            targets = []
            if r.y<.6:
                assert float(refs[b].clicks[r.k]-D(r.t))==r.y
                targets.append((b,r.k+1,a))
            pre = [(b,j,a) for j in range(1,r.k+1)]+[(a,j,b) for j in range(1,r.h+1)]
            panel.append((key,{'issue':[issue],'sign':sign,'target':targets,
                               'needed':[issue]+sign+targets,'all':pre+targets}))
    assert len(panel)==12
    for title,source in [('matched',matched),('all core',old)]:
        sheets = {refs[c].rec for c,k,b in source}
        pairs = {(c,b) for c,k,b in source}
        marks = {m for c,k,b in source for m in ((c,k,b),(b,1,c))}
        primary = [x['issue'][0] for _,x in panel]
        print(title,'clips in common, cases on clips, same pairs, reversed pairs',
              len({key[0] for key,_ in panel}&sheets),sum(key[0] in sheets for key,_ in panel),
              sum((c,b) in pairs for c,k,b in primary),sum((b,c) in pairs for c,k,b in primary))
        for lab in ('issue','sign','target','needed','all'):
            sets = [set(x[lab]) for _,x in panel if x[lab]]
            union = set().union(*sets)
            print(lab,'exact, distinct requested, cases any / complete / requested',
                  len(union&marks),len(union),sum(bool(z&marks) for z in sets),
                  sum(z<=marks for z in sets),len(sets))
            assert len({m[:2] for m in union})==len(union)
            for g in (0,9,12):
                counts = Counter(checks.get((m,g),'missing') for m in union&marks)
                if counts:
                    print('guard',g,'width votes',sorted(counts.items()))
        for key,x in panel:
            if key==('sw140b_Coda_25',13,14):
                print('B25 13/14',title,'same pair',x['issue'][0][::2] in pairs,
                      'compared Excel row / rank / votes',
                      sorted((refs[i].line,j,[checks.get(((i,j,k),g),'missing') for g in (0,9,12)])
                             for i,j,k in set(x['all'])&marks))
    print('prior count and mark crosswalk verified')


if __name__=='__main__':
    main(sys.argv[1:])
