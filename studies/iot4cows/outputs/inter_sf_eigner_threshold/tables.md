### iot4cows / inter_sf_eigner_threshold

Eigner's rejection table at the 1 and 3 dB same-SF thresholds, under both receiver rules, for ADR without power control (design item 53). The 6 dB rows are in `inter_sf_eigner`, and the Croce rows at 1 and 3 dB are in `inter_sf_threshold`, at the same seed and grid.

| Configuration | Scenario | Capacity | 95% CI | RSSI spread | Mean power | Nodes per SF at N max |
|---|---|---|---|---|---|---|
| LoRaSim rule, Eigner rejection, 1 dB threshold, ADR margin only | ADR | 159.5 | [157.6, 161.0] | 25.9 dB | 22.0 dBm | SF7 219.7, SF8 65.6, SF9 14.7 (N = 300) |
| LoRaSim rule, Eigner rejection, 3 dB threshold, ADR margin only | ADR | 135.1 | [133.8, 136.4] | 25.7 dB | 22.0 dBm | SF7 219.7, SF8 65.6, SF9 14.7 (N = 300) |
| lock rule, Eigner rejection, 1 dB threshold, ADR margin only | ADR | 143.7 | [141.7, 146.0] | 25.9 dB | 22.0 dBm | SF7 219.7, SF8 65.6, SF9 14.7 (N = 300) |
| lock rule, Eigner rejection, 3 dB threshold, ADR margin only | ADR | 154.2 | [151.0, 157.1] | 25.9 dB | 22.0 dBm | SF7 219.7, SF8 65.6, SF9 14.7 (N = 300) |

RSSI spread is the largest range of received power within one spreading factor, and it and mean power are taken at the simulated node count nearest each capacity. Nodes per SF are means over the runs.

| Configuration | Scenario | At N | Weak signal | Collided | of which another SF | CI width |
|---|---|---|---|---|---|---|
| LoRaSim rule, Eigner rejection, 1 dB threshold, ADR margin only | ADR | 152 | 0.00% | 9.55% | 1.26% | 3.4 |
| LoRaSim rule, Eigner rejection, 3 dB threshold, ADR margin only | ADR | 128 | 0.00% | 9.51% | 1.05% | 2.7 |
| lock rule, Eigner rejection, 1 dB threshold, ADR margin only | ADR | 152 | 0.00% | 10.57% | 1.26% | 4.3 |
| lock rule, Eigner rejection, 3 dB threshold, ADR margin only | ADR | 152 | 0.00% | 9.86% | 1.26% | 6.1 |

Losses are shares of transmitted packets at the simulated node count nearest each capacity.
"Of which another SF" counts collided packets that an overlap with another spreading factor took, alone or together with a same-SF overlap. "Off" marks a configuration with orthogonal spreading factors.

*Source: experiment `inter_sf_eigner_threshold` of `studies/iot4cows/experiments.py`, 30 runs per point, 27 node counts from 3 to 300, 3600 s simulated, seed 99, 2000 bootstrap replicates. Data in `studies/iot4cows/outputs/inter_sf_eigner_threshold/`. Regenerate with `python3 run.py reproduce iot4cows --only inter_sf_eigner_threshold`.*
