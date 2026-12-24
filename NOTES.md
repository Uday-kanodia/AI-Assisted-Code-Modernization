# What I checked, and what the agent got wrong

## What the agent got wrong
While working, the agent made three mistakes that checking caught:
- It first wrote the analysis with the rule hard-coded as `0.80 * 15000`. That is a second copy of the
  same rule, which is exactly the problem the repo already has between `km_wachter.py` and `settings.cfg`.
  It now imports `SERVICE_INTERVAL_KM` and `WARN_AT_PERCENT` from `km_wachter.py` instead.
- While modernizing `fleet_utils.py` it also rewrote `mean` and `chunk_list`, which nobody asked for.
  Those are dead code and should be decided on separately, not changed quietly.
- It expected a risk score to beat the 80% rule. The numbers say otherwise: the rule flags 32 cars and
  catches 17 of 26 breakdowns, the top 32 by risk catch 16. The score only helps for the 9 breakdowns the
  rule misses (it ranks 3 of them in the top 32). Claiming it was "better" would have been wrong.

## What I checked before I accepted its work
- I ran `pytest` before and after: 3 failed at the start, all 7 pass now (3 original + 4 new).
- I confirmed `SERVICE_INTERVAL_KM = 15000` and `WARN_AT_PERCENT = 80` are still in `km_wachter.py`,
  and that `git diff` on `settings.cfg` is empty, so the 15000 km interval and the 80 percent limit are untouched.
- A car at 12,000 km is flagged and one at 11,999 km is not, so the 80 percent boundary is tested directly.
- I ran `python verify.py` and the nightly `print_report` on `fleet_sample.json` to see real output,
  not just the green tests. Miles went from 160.9 to 62.1 for 100 km, which is the correct value.

## What the data actually said
Total mileage and age do not predict a breakdown. Cars that broke down averaged 53,448 km and 5.88 years,
cars that did not averaged 53,302 km and 5.89 years, a correlation of about 0.00. What does separate the two
groups is km since the last service (11,678 vs 7,261 km, correlation 0.40), then average daily km (160 vs 131,
0.25) and load factor (0.60 vs 0.51, 0.22). It is only 120 cars and 26 breakdowns, so this is a signal
and not proof.
