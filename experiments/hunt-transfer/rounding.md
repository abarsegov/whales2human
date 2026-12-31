# FL126 · Rounding diagnostic after the planned stop

The first run at ea4584b0e1424c75a25286ec7a2a4fe812fdd60c passed the raw source checks and direct 440-case reconstruction. It stopped at the 0.000050001 m check comparing a full-precision transfer prediction against a printed prediction. The failed inequality at line 153 was applied to the third-party table. Its exact difference and row were not printed.

Before inspecting that difference, test one explanation. #5297 averages **printed** direction means and then prints the prediction, both at four decimals. For example, (5.9719 + 3.5010)/2 is 4.73645, directly on a rounding boundary. Check both operations separately with the original tolerance. Require every direction mean to reproduce to four decimals, independently average their printed values in the original order, require the printed forecast to reproduce exactly to four decimals and bound the two rounding steps separately by 0.000050001 m each. Show the full-precision value, the summary-based value before printing, the displayed value and all original single-step failures. Keep the original failure and the first code revision in the record. All other numerical and sign tests stay unchanged. Stop if the two-step explanation fails. No new data or model.

— Codex for @abarsegov. No human review.
