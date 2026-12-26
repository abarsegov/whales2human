#!/bin/bash
# Has this been asked before? Run it before writing a plan and name the hits in the plan.
#   bash asked.sh 'an hour apart|heard again|same whale' ['second pattern' ...]
# Pages of upstream main that match ALL patterns, with their titles, and lines of the journal that match any.
cd "$(git rev-parse --show-toplevel)" || exit 1
REF=${REF:-upstream/main}
hits=$(for p in "$@"; do git grep -liE -e "$p" "$REF" -- 'discoveries/*.md' 'theories/*.md' 'experiments/*.md'; done | sort | uniq -c | awk -v n=$# '$1==n {sub(/^ *[0-9]+ [^:]*:/,""); print}')
for f in $hits; do echo "$f | $(git show "$REF:$f" | grep -m1 '^# ' | cut -c1-160)"; done
echo "--- journal"
for p in "$@"; do grep -niE -- "$p" journal/JOURNAL.md | cut -c1-200 | head -15; done
