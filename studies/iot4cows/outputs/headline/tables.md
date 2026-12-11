### iot4cows / headline

Capacity at the three legal 125 kHz data rates for a 32-byte payload in US915: SF7 optimistic, SF8 deployed, SF9 conservative.

| Scenario | Capacity at DER = 0.9 | 95% CI |
|---|---|---|
| SF7 | 88.0 | [87.1, 89.1] |
| SF8 | 49.9 | [49.3, 50.5] |
| SF9 | 26.3 | [25.6, 27.1] |

| Spreading factor | Airtime of the frame (ms) | Share of time one node occupies the air | Low-data-rate optimisation |
|---|---|---|---|
| SF7 | 92.416 | 0.616% | off |
| SF8 | 164.352 | 1.096% | off |
| SF9 | 308.224 | 2.055% | off |

Frame of 45 bytes: 32 of application payload plus 13 of LoRaWAN header. Bandwidth 125 kHz, coding rate 4/5, 8 preamble symbols, explicit header, CRC on. Mean send interval 15 s.

Airtime is the time on air of the whole frame, the application payload plus the LoRaWAN header, as core.airtime_ms computes it. The occupancy fraction is that airtime divided by the mean send interval, so it is the share of time one node occupies the air. It is per node. It is not the offered load on a channel or on the gateway, which also depends on how many nodes send and on how many channels they spread over.

*Source: experiment `headline` of `studies/iot4cows/experiments.py`, 30 runs per point, 27 node counts from 3 to 300, 3600 s simulated, seed 99, 2000 bootstrap replicates. Data in `studies/iot4cows/outputs/headline/`. Regenerate with `python3 run.py reproduce iot4cows --only headline`.*
