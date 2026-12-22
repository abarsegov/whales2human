# The apparent 80% floor depends on how the clock is chosen

[Plan](https://github.com/abarsegov/whales2human/blob/6c39fee63e892bba776b8ea2b920fa7096e38db5/experiments/maker-continuous-plan.md) · [Output](maker-continuous-output.txt) · [Grid results](maker-clock.md) · [Geometry](maker-range.md)

The original grid leaves 35 perfect earlier fits. If offset and drift vary continuously inside the same rectangle, the worst fit on the 28 later stretches scores **22/28 (78.6%)**. The best scores 28/28. Only 18 individual stretches agree with the cue under every earlier fit, versus 22 on the grid. This fails the 80% guarantee between grid points. It leaves the previously specified nearest-grid choice and the original PR's fitted-grid test intact.

The tighter depth and change screen still gives 41–45 agreements out of 45, with 38 always correct. Removing the one constraint forcing opposite orders gives **18–45**, the same range as the loose screen, with 12 always correct. Removing any of the other three individually leaves 41–45. The same 50 stretches and all 45 names remain throughout.

The calculation clips the offset and drift rectangle with half planes for each sign and each depth floor. The absolute change condition is a union of two strips because the absolute difference of two absolute values equals the smaller magnitude of their sum and difference. Each resulting convex piece has fixed score signs in the interior of each face. The vertices, edge midpoints and mean of the vertices cover these cases, including segments and points. The early-fit test discards any probe tied on an early name. Arithmetic after extraction uses exact fractions of floating inputs. Floating time and depth measurements themselves remain uncertain.

Run beside maker_range.py, with the same Python, NumPy, unmodified upstream scorer and local S429C file as the [first split](maker-clock.md).

```sh
python -I -B maker_continuous.py /path/to/click_maker.py /path/to/clall.txt
```
