"""Independent relational check on the two parent CSV files, standard library only."""
import csv
from pathlib import Path
import sqlite3
import sys

db = sqlite3.connect(':memory:')
for name in ('decisions', 'candidates'):
    path = Path(sys.argv[1]) / ('id-range' + name + '.csv')
    with path.open(newline='', encoding='utf-8-sig') as f:
        data = csv.reader(f)
        cols = next(data)
        if not all(c.isascii() and c.isidentifier() for c in cols):
            raise ValueError("unexpected columns")
        db.execute('create table ' + name + ' (' + ','.join(cols) + ')')
        db.executemany('insert into ' + name + ' values (' + ','.join('?' for c in cols) + ')', data)

db.executescript("""
create view panel as
select d.mic, d.sequence, c.track = d.reference as isref,
       cast(c.both as real) as err, cast(c.surface as real) as surf,
       cast(c.support as integer) as n
from candidates c join decisions d using (mic, sequence)
where d.method='both' and d.eligible='1' and d.reference<>''
      and cast(c.support as integer)>=2;
""")
assert db.execute('select count(*), sum(isref) from panel').fetchone() == (37, 10)
# One rule is applied to every row. There is deliberately no equality on
# microphone or sequence in the subquery comparing references and rivals.
for condition in ('', 'and r.n >= x.n', 'and r.n >= x.n and r.surf <= x.surf'):
    print('globally safe', db.execute("""
    select count(*) from panel x where x.isref and not exists
      (select 1 from panel r where not r.isref and r.err <= x.err """ + condition + ')').fetchone()[0])

print('error alone, reference removal only', db.execute("""
with levels(t) as (select 0 union select err from panel),
cases as (
    select t, mic, sequence,
           sum(isref and err <= t) as ref,
           sum(not isref and err <= t) as rivals
    from levels cross join panel group by t, mic, sequence
),
ok as (
    select t, sum(ref and rivals=0) as kept from cases
    group by t having sum(rivals=1)=0
)
select max(kept) from ok
""").fetchone()[0])
