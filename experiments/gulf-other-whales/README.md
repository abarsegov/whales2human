# Does the common way inside the Gulf of Maine last beyond one whale?

[Plan](plan.md). `other_whales.py` needs numpy, scipy and `distances.csv` of @lemonleks ([link](https://github.com/lemonleks/whales2human/tree/788f900dd6b/experiments/whale-distances)).

```sh
python3 other_whales.py count distances.csv    # count.txt
python3 other_whales.py power distances.csv    # power.txt, half a minute, made-up whales only
python3 other_whales.py score distances.csv    # score.txt
python3 other_whales.py after distances.csv    # after.txt, no vote
```
