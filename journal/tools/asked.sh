#!/bin/bash
# Has this been asked before? Run it before writing a plan and name the hits in the plan.
#   bash asked.sh 'an hour apart|heard again|same whale' ['second pattern' ...]
# Pages of upstream main and headings of the journal that match ALL patterns, with title and status row.
cd "$(git rev-parse --show-toplevel)" || exit 1
REF=${REF:-upstream/main}
files=$(git ls-tree -r --name-only "$REF" discoveries theories experiments | grep '\.md$')
for p in "$@"; do files=$(for f in $files; do git show "$REF:$f" | grep -qiE -- "$p" && echo "$f"; done); done
for f in $files; do echo "$f | $(git show "$REF:$f" | grep -m1 '^# ' | cut -c1-160)"; done
echo "--- journal"
for p in "$@"; do git show HEAD:journal/JOURNAL.md | grep -niE -- "$p" | cut -c1-200 | head -15; done
