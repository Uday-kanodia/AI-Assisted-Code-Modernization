# PitWall - know which cars need the workshop before they break down

*Built on KM-Waechter, the service rules for Vossberg Mobility (a fictional company used for teaching).*

## Who it is for
Fleet managers and workshop planners at rental, leasing and delivery companies that run
hundreds to thousands of vehicles and still read a nightly text printout to decide who goes
to the workshop.

## What it does
- **One screen for the whole fleet.** Every car is a tile: wear against the service interval
  on the left, RiskRadar breakdown risk on the right. Search by car, filter to Due, Overdue
  or Hidden risk.
- **The 80% rule, unchanged.** A car is flagged at 80% of its 15,000 km interval, using the
  same `needs_service` code that runs the nightly report. Missing readings are never
  mis-flagged.
- **RiskRadar.** A 0-100 score from the two factors that actually separate broken-down cars
  in the history (km since last service, daily km). Total mileage and age did not, so they
  are not used.
- **What-if slider.** Drag "km since last service" for any car and see wear, status and risk
  update instantly.

## What it is worth
- **Fewer surprise breakdowns.** In the 120-car history, cars under the 80% limit still
  broke down 9 times (9 of 88). RiskRadar surfaces the ones to watch before the rule would.
- **Better workshop planning.** Seeing who is due and who is trending toward it turns a
  nightly list into a schedule.
- **Cheap to adopt.** One page, no installs beyond Python, runs on the data the fleet
  already has (odometer and last-service reading).

Illustrative pricing for a real product: a per-vehicle monthly fee. At 6,000 cars, even a
small fee per car per month is a meaningful annual contract, and avoiding a single
breakdown-related rental loss or tow can pay for months of it.

## Honest limits
- The history is only 120 cars and is fictional. RiskRadar's "hidden risk" list is 3 cars
  (2 of which broke down). That is a promising signal, not proof; it needs real fleet data
  and a hold-out test before anyone relies on it.
- The score is a simple ranking, not a trained model. That keeps it explainable.

## Run it
```
python pitwall_server.py     # opens http://localhost:8765
python pitwall.py            # text version in the terminal
```
