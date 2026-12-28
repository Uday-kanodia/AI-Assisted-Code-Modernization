# What I checked, and what the agent got wrong

## What the agent got wrong
Even after the wear maths was fixed, the report used %d for the average, so the decimals
were cut off. Miles factor was also upside down (100 km showed as 160.9 miles) and no
test caught it. load_factor looked like a second cause of breakdowns, but it's almost a
copy of avg_daily_km.

## What I checked before I accepted its work
I ran the tests before and after. 3 failed at first, now all 12 pass. verify.py confirms
the 15000 km and 80% rules are not changed, and I added a test for the 12,000 km limit.
I also checked that everything is pushed to GitHub.

## What the data actually said
Broken down cars had gone longer since last service (11,700 vs 7,300 km) and drove more
per day (160 vs 131 km). Total mileage and age made no difference, so "old cars break
down more" is not true in this data.