# What I checked, and what the agent got wrong

## What the agent got wrong
The agent first typed the 80% and 15,000 km rule into the analysis as fixed numbers.
That makes a second copy that could drift from the real rule. I caught it by reading
the code, and it now imports both values from km_wachter.py.

## What I checked before I accepted its work
I ran pytest (3 tests failed at the start, all 7 pass now) and verify.py (11 of 11
pass). A car at 12,000 km since service is flagged and one at 11,999 km is not.
The rule values and settings.cfg are unchanged, and 100 km now shows as 62.1 miles.

## What the data actually said
Km since last service separates broken-down cars best (11,678 vs 7,261 km), then
daily km (160 vs 131) and load factor (0.60 vs 0.51). Total mileage and age looked
obvious but made almost no difference. With only 120 cars and 26 breakdowns, this
is a hint, not proof.
