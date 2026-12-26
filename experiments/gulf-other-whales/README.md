# Does the common way inside the Gulf of Maine last beyond one whale?

[Plan](plan.md). `other_whales.py` needs numpy, scipy and `distances.csv` of @lemonleks ([link](https://github.com/lemonleks/whales2human/tree/788f900dd6b/experiments/whale-distances)).

```sh
python3 other_whales.py count distances.csv    # count.txt
python3 other_whales.py power distances.csv    # power.txt, half a minute, made-up whales only
python3 other_whales.py score distances.csv    # score.txt
python3 other_whales.py after distances.csv    # after.txt, no vote
```

After the score ([attacks](attacks.txt)) and the [second plan](plan-pulses.md), which tells whales apart by their pulses, with the tables of [`../who`](../who/plan.md):

```sh
python3 together.py distances.csv       # together.txt, both marks, no vote
python3 attacks.py distances.csv        # attacks.txt, no vote
python3 turns.py distances.csv          # turns.txt, recorders that turn, made up
python3 marks.py count distances.csv    # marks-count.txt
python3 marks.py power distances.csv    # marks-power.txt, made-up ways only
python3 marks.py score distances.csv    # marks-score.txt
```
