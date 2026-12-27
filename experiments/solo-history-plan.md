# SLH · Could updates from earlier solos explain the clock failures?

@abarsegov with Codex · 27 December 2026. Exploratory follow-up to
[@weals-theater's #4016](https://github.com/DenisSergeevitch/whales2human/pull/4016)
at a441b18bc6cddd4a2d6b4e9ec61e8bc57595d9ee. I know the rigid failures, free-duration
witness and recommendation to calibrate from earlier solo calls.
I have not counted earlier solos or run the history-conditioned tests.

**Question.** Suppose a role has a fixed click template until its
previous solo history changes. Can the two roles then fit a single
variable-speed clock in every retained overlap? Allow a completely
new template at each update. This is more freedom than updating
only its scale. The null allows arbitrary fitted initial templates
even where no prior solo is observed. No earlier calls are fabricated.

1. **SLH-01.** Use [S19A](../SOURCES.md#s19a-retagged-deployment)
   and the [two exact panels](clock-order/joint-plan.md). Verify
   both 74-block, 454-overlap rosters and the K=2, ±2 ms rigid
   failures (9 and 7 respectively, none for separate clocks).
   Take as a solo any eligible call within Tag, REC and Bout
   whose first-to-last span overlaps no other eligible span for
   positive time, including same-role calls and calls failing the
   pair duplicate screen. Count earlier solos ending strictly before
   the earlier onset in each retained overlap. Require the same
   Focal and Whale locally. Count support for any form and the
   exact template including type and count, with at least one and
   at least two prior solos on both sides. Report also for originally
   failing blocks. Check all histories with a second implementation.
   These are optimistic availability counts: the eventual form is
   granted for matching and the absence of other marks is uncertain.
2. **SLH-02.** Keep all original blocks and edges. Give a fresh
   template to a repeated form (i) after each completed solo of
   that form, (ii) after any completed solo by the role, then
   (iii) after any completed solo in the block, regardless of role.
   Only the history index changes. The current overlap's timings
   are not used to choose whether to refresh. Call-specific onsets
   and positive clock ranges remain as in the parent. Test all
   original failures with the parent's rationally checked linear
   inequalities. Initially passing blocks remain possible by
   reusing their solution. Also require the unrestricted control
   assigning each call its own shape to succeed. Report the two
   labels separately and count conservative date groups.
3. **SLH-03.** Challenge the broadest solo rule. Let an eligible
   call count as a potential solo if no other eligible span
   overlaps it by **more than 4 ms**, permitting ambiguity from
   the marking allowance. Grant updates at the observed end
   strictly before each call starts. This tests extra opportunities
   with the history clock held fixed. Check also (a) retaining
   only overlaps isolated from any third eligible call and
   (b) permitting an update after **every** completed eligible
   call in the block, including previous overlaps. Apply (a)
   and (b) separately, with (a) using the 4 ms solo rule. Keep
   original block denominators and report empty subsets. Check
   whether any failures agree across type fields by block.

Any surviving failure at a specified rule excludes that update-only
explanation for the corresponding panel. Require at least two date
groups with surviving failures on both classifications for a
multi-group discrepancy. Passing feasibility only shows possibility.
These are constraints on marked timing, not forecasts of chosen
templates. A clock driven by elapsed time, a continuous internal
state, extra unmarked calls, changing paths or other roles can
invalidate the model. No claim of a physiological twofold limit,
hearing or imitation. No adjustment of the timing tolerance or
search for new examples. Withhold any uncertified decision. Stop
after the three checks and release only aggregate counts and code.
