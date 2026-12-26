"""OR-01. Run only the upstream numerical checks without substituting a proof."""
import hashlib
import json
from pathlib import Path
import sys

study = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(study))
import replay

s19, s01 = map(Path, sys.argv[2:4])
report, tables, checks, generated = replay.analyse(s19)
summary = replay.extract(report)
replay.check_reference(summary, json.loads((study/'expected.json').read_text()))
original = (study/'OpenerData.lean').read_bytes()
assert generated.encode() == original
extra = replay.independent.extra_link(s19, s01)
print('S19A, S01 and seven parent source checks OK. Reference receipt matched.')
print('S01 alternate link', extra)
print('loss checks', checks['independent']['loss_checks'], 'integer-enclosed operators',
      report['integer']['integer_operator_solves'])
print('OpenerData.lean exact bytes', len(original), 'SHA-256', hashlib.sha256(original).hexdigest())
print('pass counts positive then >2%', summary['pass_counts']['refit_both'])
print('Numerical and table checks only. Lean is a separate stage.')
