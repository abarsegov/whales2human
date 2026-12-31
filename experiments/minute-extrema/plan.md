# Vertical movement that three minute steps cannot show

FL301 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
Exploratory audit of [@TeaOwl's #5443 plan](https://github.com/DenisSergeevitch/whales2human/pull/5443)
at e44e4e62ab268a689eea9174d02f2539d4a8d809. That question
uses only the depth at the start of each minute. The same archive
reports extrema. Do those summaries force extra reversals on B?
Does the high-minus-low contrast on A change with this extra
information? Earlier #1774 and #5437 results, the
[Dominica refinement](https://github.com/abarsegov/whales2human/blob/49a275293416b2b1bfc1cd243306e2275a9e85cd/experiments/retrace-resolution/README.md)
and Norwegian tag coverage are known. No Norwegian #5443 scores
seen or new reservations.

## Data and exposure

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), OSF
g698z experiment_clean.RData v1, SHA-256
22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9.
Use [#3847's reader](../tagged-course/norway/table.py), verify
minute labels with headings.csv.gz and use the UPAS, SON and
Session rules of [#5408](../sonar-runs/screen.py). Match the
37,301 minutes including 715 flagged Baseline rows. Interpret
depth_first, depth_min and depth_max as a common minute summary.
Check first between min and max and report any exceptions. Do
not silently correct them. Use datetime rounded to UTC milliseconds
and median of datetime minus sfromtot as each tag's origin, rounded
to milliseconds. Convert local click seconds to integer microseconds
and add the tag origin.

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt f35af43, SHA-256
266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Unique times, no click-depth requirement. Groups sw05_199abc,
sw17_182ab, sw17_186ab, sw19_241ab, sw19_255bc and sw19_259ab,
all directed pairs within group. No 244a list for 245a. Multiple
views of the same deployment stay together. Animal identity,
source, arrival and common prey are unresolved.

These are secondary data on sonar studies. The known-faults list
at 59ab059ffc656b64a2c79fe8441c1537fc88dde5 flags all selected lists except
259a as sonar tags. Removing all flagged deployments leaves zero
pairs. Label the result accordingly. Exclude locally flagged
minutes. Also require all follow-up through t+180 strictly before
the group's earliest exposure flag as a separate stricter screen
applied without rematching. Check the effect of excluding short
lists 199abc, 186a, 241b and 259b and of retaining rapid clicks.
No claim of silence or confirmed buzzes. No use of compass data.

## Rebuild the nominal comparison

At each B minute start t require contiguous minutes B −6 through 0
and A −1 through 0 ending at its last tick at or before t, age <60 s.
Require finite depth_first and unflagged Baseline throughout, depths
≥100 m at the last two ticks on each. Allow 1 ms rounding in a
minute step. Session classification is retrospective. At t−60 and
t on both tags require a listed mark aged 0–5 s. Start a new bout
on a raw gap ≥480 s. Count marks in (t−60,t] excluding all members
of runs of at least five consecutive gaps <.2 s through t, including
earlier context. Veto five consecutive raw marks inside the minute
matching on both tags within 2.5 s at the first and 2 ms per gap.

Visit chronologically within direction. Match to the nearest unused
eligible issue 180–900 s earlier in the same two bouts, A count gap
≥10, B gap ≤20, end depths within 100 m and signed one-minute depth
changes within 30 m on each animal. Consume both before requiring
B's next three contiguous finite unflagged Baseline depths, with
no future click screen. If parent counts differ, reconcile before
claiming a replay. Never replace a pair for missing extrema.

## Lower bound and interpretation

For each three-minute segment [−6,−3], [−3,0] and [0,+3] on B
take the smaller of summed rises and descents. With four tick depths
this is R0. For each minute from depth x to the **next** tick y,
the path has to visit both m and M (this minute's low and high).
Minimum required path length in that minute is

    M−m + min(|x−m|+|M−y|, |x−M|+|m−y|).

Sum over the three minutes, subtract the absolute change between
the outside endpoints and divide by two for Rmin. Verify by direct
rise/descent over all eight visit orders on the same starting and
ending ticks, including synthetic monotone and hidden-turn checks.
Require Rmin ≥ R0. Do not require y inside the previous range.
Missing or inconsistent summaries make the comparison unavailable.
This minimum ignores unobserved repeated extrema. The difference
between two such minima need not bound the true difference.

Primary measurement is Rmin−R0. Average high-minus-low A contrasts
within group then equally over groups. Compare the following
contrast minus concurrent against 1 m. Show R0 and Rmin separately,
and the number of following segments with R0 zero and Rmin ≥1 m.
Require three groups with at least ten matched comparisons, a positive
difference on every group omission, following contrast larger than
both earlier contrasts and positive Rmin change. Rebuild shifting A
marks and minute grid together by ±60 and ±300 s. Require primary
positive at ±60 and above both ±300 values. Check positive under
the pre-exposure restriction with adequate support. Failure or
insufficient coverage is reportable. The grids and acoustic marks
are observed repeatedly. No inference from independent row counts.
