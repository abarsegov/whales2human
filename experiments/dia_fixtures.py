"""No field data. Exercise partitions, day weights and robustness fixtures."""
import sys
from pathlib import Path
from fractions import Fraction as Q
from io import StringIO
from contextlib import redirect_stdout

sys.path.insert(0, str(Path(__file__).resolve().parent))
import depth_identity as d


def check():
    assert [d.classify(*x) for x in [((1,), (1,)), ((1, 2), (2, 1)), ((1,), (1, 2)),
                                    ((1, 5), (2,))]] == list(d.CATEGORIES)
    days = ["20200503", "20200504", "20200614", "20200615", "20200617"]
    blocks = d.block_ids(days)
    assert list(blocks.values()) == [1, 1, 2, 2, 3]
    data, dates, cat = {}, {}, {}
    for i, (day, gain) in enumerate(zip([days[0], days[0], days[1], days[2]], [1, 3, -2, 6])):
        q = (str(i), 0, 120)
        data[q] = tuple(map(Q, (4, 4+gain, 6, 5)))
        dates[q], cat[q] = day, d.CATEGORIES[i]
    with redirect_stdout(StringIO()):
        d.totals(cat, data, dates)
        result = d.display("fake", data, dates, blocks)
        assert result["delta"] == 2 and result["block"] == 3 and result["deletion"] == 0
        assert d.display("none", {}, dates, blocks) is None
    sample = dict(last_rate="-1.5623", rate_before="0.2345", depth_m="489.0", next_rate="0.1234",
                  neighbours_depth_m="180.1", neighbours_rate="1.4444")
    before = dict(sample, neighbours_depth_m="321.9", neighbours_rate="0.3344")
    assert len(set(d.score(sample, before))) == 4
    assert d.means(sample, {1: (1., 100.), 2: (2., 300.)}, {2}) == dict(
        sample, neighbours_depth_m="300.0", neighbours_rate="2.0000")
    print("DIA: partition, mean, date/block weighting, deletion, decomposition and arithmetic passed")


if __name__ == "__main__":
    check()
