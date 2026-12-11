### iot4cows / sf8_threshold

Fixed SF8 at the 1 and 3 dB same-SF capture thresholds under both receiver rules, the cells that `receiver` leaves empty (design item 53). Its 6 dB rows are in `receiver`, at the same seed and grid. No rejection table: every node is on SF8, so there is no other spreading factor for it to act on.

| Configuration | Scenario | Capacity | 95% CI | RSSI spread | Mean power | Nodes per SF at N max |
|---|---|---|---|---|---|---|
| LoRaSim rule, 1 dB threshold | SF8 | 71.4 | [70.9, 71.9] | 26.8 dB | 22.0 dBm | SF8 300.0 (N = 300) |
| LoRaSim rule, 3 dB threshold | SF8 | 59.6 | [59.0, 60.1] | 25.0 dB | 22.0 dBm | SF8 300.0 (N = 300) |
| lock rule, 1 dB threshold | SF8 | 56.4 | [55.8, 57.0] | 24.6 dB | 22.0 dBm | SF8 300.0 (N = 300) |
| lock rule, 3 dB threshold | SF8 | 60.3 | [59.8, 60.9] | 25.0 dB | 22.0 dBm | SF8 300.0 (N = 300) |

RSSI spread is the largest range of received power within one spreading factor, and it and mean power are taken at the simulated node count nearest each capacity. Nodes per SF are means over the runs.

| Configuration | Scenario | At N | Weak signal | Collided | CI width |
|---|---|---|---|---|---|
| LoRaSim rule, 1 dB threshold | SF8 | 77 | 0.00% | 10.71% | 0.9 |
| LoRaSim rule, 3 dB threshold | SF8 | 65 | 0.00% | 10.85% | 1.1 |
| lock rule, 1 dB threshold | SF8 | 54 | 0.00% | 9.59% | 1.1 |
| lock rule, 3 dB threshold | SF8 | 65 | 0.00% | 10.74% | 1.1 |

Losses are shares of transmitted packets at the simulated node count nearest each capacity.

*Source: experiment `sf8_threshold` of `studies/iot4cows/experiments.py`, 30 runs per point, 27 node counts from 3 to 300, 3600 s simulated, seed 99, 2000 bootstrap replicates. Data in `studies/iot4cows/outputs/sf8_threshold/`. Regenerate with `python3 run.py reproduce iot4cows --only sf8_threshold`.*
