# Breakdown Radar - pitch

*Built on KM-Wächter, a fictional Vossberg Mobility fleet service. All data in this repo is invented for teaching.*

## Who it is for
Fleet operations managers and maintenance planners who run a few hundred to a few thousand vehicles
(leasing firms, car-sharing, delivery and logistics fleets) and today service cars on one rule: "flag at 80%
of the service interval".

## The problem
A mileage rule only tells you a car is *nearly due*. It says nothing about which cars are most likely to fail
*before* they are due. In the sample data, 9 of 26 breakdowns happened in cars the 80% rule had not flagged.

## What it does
- Compares cars that broke down with cars that did not, column by column, and shows which factors really matter.
- Scores every car 0-100 for breakdown risk from only those factors, and ranks the whole fleet.
- Shows the plain 80% rule next to the ranking, car by car, using KM-Wächter's own `needs_service()`.
- One click shows only the breakdowns the rule missed.

## What the data says (120 cars, 26 breakdowns)
- Total mileage and car age have **no** link to breakdowns (correlation about 0.00). Cars that broke down averaged
  53,448 km, cars that did not 53,302 km.
- What does matter: km since last service (correlation 0.40; 11,678 vs 7,261 km), daily km (about 0.25; 160 vs 131) and
  load factor (about 0.2; 0.60 vs 0.51).
- Honest result: the 80% rule flags 32 cars and catches 17 breakdowns; Radar's top 32 catch 16. Radar is **not**
  better overall. Its value is finding some of the failures the rule misses (3 of the 9 are in its top 32) and
  telling the team *why* a car is risky.

## What it is worth (illustrative, replace with your own costs)
These figures are assumptions, not data from this repo:
- Assume an unplanned breakdown costs 1,500 and a planned service visit 400, so each avoided breakdown saves 1,100.
- If Radar lets a fleet of 6,000 cars pre-empt a share of the roughly 2.5% extra breakdowns the rule misses
  (3 per 120 cars in the sample), that is about 150 cars a year. 150 x 1,100 = about 165,000 per year, before
  subtracting the cost of servicing the false alarms (half of Radar's top 32 did not break down).
- The real value depends on your own costs and on a much larger data set than 120 cars.

## Limits to state up front
- Small sample: this is a signal, not proof.
- Scores come from correlations, not from a trained model; there is no test on unseen cars yet.
- The data is fictional.

## Run it
```
python radar.py          # then open http://127.0.0.1:8000
python -m pytest         # 7 tests
python verify.py         # 11 of 11 checks
```
Needs Python and pandas only. The page is one HTML file with no external libraries.
