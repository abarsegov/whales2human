"""OR-06. Check the PR's changed receipt against the original replay and run its updated test."""
from pathlib import Path
import csv
import json
import sys
import unittest

before, after, source, results = map(lambda p: Path(p).resolve(),sys.argv[1:5])
sys.path.insert(0,str(after))
import replay
import test_controls

fixed = ['study.py','independent.py','sensitivity.py','enclose.py','observed.py','oracle.py',
         'proof.py','CheckOpener.lean','Opener.lean','OpenerData.lean','OpenerCases.lean']
for filename in fixed:
    assert (before/filename).read_bytes() == (after/filename).read_bytes(),filename
print('Unchanged source, solver and proof files', len(fixed))
old = json.loads((before/'expected.json').read_bytes())
new = json.loads((after/'expected.json').read_bytes())
assert new == dict(old, negative_deletion_worlds=6)
print('Only new expected field: negative_deletion_worlds',new['negative_deletion_worlds'])
with (results/'panels.csv').open(newline='') as f:
    reader = csv.reader(f)
    head = next(reader)
    rows = []
    for row in reader:
        for col in ('rows','negative','above_2'):
            i=head.index(col)
            row[i]=int(row[i])
        for col in ('rel_min','rel_max'):
            i=head.index(col)
            row[i]=float(row[i])
        rows.append(row)
assert sum(r[1]=='40' and r[0] in new['omissions_40'] for r in rows)==24
replay.check_panel_rows(new,(' '.join(head),rows))
print('Old replay checked by new panel guard: 24/24 rows')
test_controls.CSV=source
suite=unittest.TestSuite([test_controls.Tests('test_receipt_detects_changes')])
run=unittest.TextTestRunner(verbosity=2).run(suite)
assert run.wasSuccessful() and run.testsRun==1 and not run.skipped
print('Updated test_receipt_detects_changes passed, including panel mutations and missing row')
