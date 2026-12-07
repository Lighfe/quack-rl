# Per-phase policy entropy: L1, S11 and the B2 start (December 2026)

Issue: #334 (stage #335). Script: `scripts/phase_entropy.py`, logic in
`src/quack_rl/rl/phase_entropy.py`.

## What was measured

For each model, the entropy (nats) of the masked action distribution, as `MaskablePPO` uses it,
per game phase, on two sources of states:

- **dataset**: all 205,236 recorded states of `data/datasets/rulebots/dataset.npz` (rule-bot
  games), legal actions from the stored `mask`
- **own games**: 100 games against each preset bot (300 games), the model as a `PolicyBot` in
  `sampled` mode, seed 0, game i with chance seed i, seats alternating

The phase is read from the `phase.*` entries of the observation. Decisions with one legal action
are left out of the rows (their count is printed under each table). `mean_logk` is the mean log of
the number of legal actions, the maximum entropy for comparison; `top>0.99` is the share of
decisions whose top action has probability above 0.99. The own-games source also prints the
overall mean entropy over all decisions (one legal action counts as 0) and over the decisions
with two or more legal actions.

Models (run folders read, nothing written there):

- L1 seeds 0-3: `data/experiments/L1/seed<k>/checkpoints/step_4235264.zip`
- S11 seeds 0-3: `data/experiments/S11/seed<k>/checkpoints/step_962560.zip`
- B2 seeds 0-3: `data/experiments/B2/seed<k>/model.pt`, the step-0 actor (a fresh MaskablePPO
  with `hidden` 256 whose actor is loaded with `load_bc_into_actor`, as at the start of L1/S11)

Commit the runs ran on: `8646ed9b56c4d2416078107b3eb8fb2d1cbf2514`. Commands (each inside
`systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -v`):

```
uv run --group rl python scripts/phase_entropy.py data/experiments/L1/seed0/checkpoints/step_4235264.zip data/experiments/L1/seed1/checkpoints/step_4235264.zip data/experiments/L1/seed2/checkpoints/step_4235264.zip data/experiments/L1/seed3/checkpoints/step_4235264.zip --games 100
uv run --group rl python scripts/phase_entropy.py data/experiments/S11/seed0/checkpoints/step_962560.zip data/experiments/S11/seed1/checkpoints/step_962560.zip data/experiments/S11/seed2/checkpoints/step_962560.zip data/experiments/S11/seed3/checkpoints/step_962560.zip --games 100
uv run --group rl python scripts/phase_entropy.py data/experiments/B2/seed0/model.pt data/experiments/B2/seed1/model.pt data/experiments/B2/seed2/model.pt data/experiments/B2/seed3/model.pt --games 100
```

All three exited with code 0.

## Reading

Every number below is from the output in the next section.

- **The BC start is uncertain in the shop and nearly nowhere else.** B2 shop entropy is
  0.776-0.863 on the dataset and 0.784-0.909 in own games, against a `mean_logk` of 2.100
  (dataset) and 2.083-2.131 (own games); only 0.004-0.013 (dataset) and 0.003-0.012 (own games)
  of its shop decisions have a top action above 0.99. Its brew entropy is 0.097-0.121 (dataset)
  and 0.104-0.116 (own games), with 0.739-0.785 of the dataset brew decisions above 0.99.
- **PPO cuts the shop entropy most.** Dataset shop entropy falls to 0.219-0.467 in S11 and
  0.108-0.321 in L1; own-games shop entropy to 0.159-0.462 (S11) and 0.092-0.387 (L1). The share of
  near-deterministic shop decisions rises from 0.004-0.013 (B2, dataset) to 0.381-0.587 (S11) and
  0.454-0.757 (L1).
- **After PPO the shop is not always the most uncertain phase.** On the dataset, shop has the
  highest mean entropy in L1 seeds 0 and 2 (0.321, 0.191), but not in seed 1 (restart 0.425 is
  higher) or seed 3 (restart 0.264 and card_choice 0.263 are higher, shop 0.108). The restart and
  choice rows are small (759 and 3,770 dataset decisions, 97-842 in own games).
- **Brew decisions dominate the count.** On the dataset 152,364 of the rows are brew decisions
  with two or more legal actions, against 18,993 shop decisions; in own games 17,370-25,102 brew
  against 3,003-4,002 shop. The overall own-games mean over all decisions is B2 0.158-0.177,
  S11 0.082-0.140 and L1 0.081-0.148, so a single average hides the shop rows.
- **No `unknown` states**: every dataset state and every own-games decision has exactly one
  `phase.*` flag. `card`, `resolve` and `game_over` have no decisions (count 0 in every table).

For the owner's working guess (the L1 plateau comes from the shop): the shop is where the BC
start leaves most room, and where PPO has moved the policy most toward deterministic choices by
L1; it is still the largest entropy row in two of four L1 seeds. Whether the remaining shop
choices are good ones is not measured here (follow-up #342 looks at buy patterns).

## Full output

### L1

```
rules v2.3; entropy in nats over the legal actions

=== model: data/experiments/L1/seed0/checkpoints/step_4235264.zip (PPO) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.204        4.01       1.256       0.597
restart              759       0.001        2.00       0.693       0.997
brew              152364       0.121        2.28       0.790       0.662
resolve                0           -           -           -           -
choice              3770       0.233        2.00       0.693       0.428
shop               18993       0.321       10.01       2.100       0.454
ruby                7570       0.023        2.76       1.002       0.938
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (26637 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          798       0.225        4.05       1.272       0.548
restart               97       0.000        2.00       0.693       1.000
brew               17370       0.131        2.05       0.714       0.623
resolve                0           -           -           -           -
choice               315       0.265        2.00       0.693       0.381
shop                3396       0.387        8.83       1.957       0.352
ruby                1550       0.053        2.95       1.077       0.855
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 3111
overall mean entropy: all decisions 0.148 (n=26637); two or more legal actions 0.167 (n=23526)
win rate vs bot:topchip-draw20-pts6: 0.295 (27W 5D 68L)
win rate vs bot:spendmost-draw20-pts6: 0.280 (28W 0D 72L)
win rate vs bot:blackpurple-draw20-pts6: 0.390 (38W 2D 60L)
time: 67 s

=== model: data/experiments/L1/seed1/checkpoints/step_4235264.zip (PPO) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.260        4.01       1.256       0.471
restart              759       0.425        2.00       0.693       0.101
brew              152364       0.105        2.28       0.790       0.695
resolve                0           -           -           -           -
choice              3770       0.185        2.00       0.693       0.512
shop               18993       0.200       10.01       2.100       0.595
ruby                7570       0.192        2.76       1.002       0.478
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (34096 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          800       0.168        4.13       1.286       0.645
restart              123       0.379        2.00       0.693       0.138
brew               23813       0.056        2.28       0.806       0.843
resolve                0           -           -           -           -
choice               842       0.102        2.00       0.693       0.734
shop                3546       0.194        9.75       2.055       0.580
ruby                2061       0.222        2.55       0.916       0.402
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 2911
overall mean entropy: all decisions 0.081 (n=34096); two or more legal actions 0.088 (n=31185)
win rate vs bot:topchip-draw20-pts6: 0.670 (63W 8D 29L)
win rate vs bot:spendmost-draw20-pts6: 0.660 (63W 6D 31L)
win rate vs bot:blackpurple-draw20-pts6: 0.600 (57W 6D 37L)
time: 77 s

=== model: data/experiments/L1/seed2/checkpoints/step_4235264.zip (PPO) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.088        4.01       1.256       0.790
restart              759       0.080        2.00       0.693       0.776
brew              152364       0.085        2.28       0.790       0.750
resolve                0           -           -           -           -
choice              3770       0.062        2.00       0.693       0.814
shop               18993       0.191       10.01       2.100       0.562
ruby                7570       0.008        2.76       1.002       0.981
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (31040 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          804       0.070        3.98       1.248       0.827
restart              108       0.040        2.00       0.693       0.880
brew               21022       0.088        2.44       0.868       0.735
resolve                0           -           -           -           -
choice               564       0.015        2.00       0.693       0.956
shop                3636       0.195        9.74       2.018       0.573
ruby                2000       0.009        2.15       0.755       0.971
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 2906
overall mean entropy: all decisions 0.085 (n=31040); two or more legal actions 0.094 (n=28134)
win rate vs bot:topchip-draw20-pts6: 0.490 (47W 4D 49L)
win rate vs bot:spendmost-draw20-pts6: 0.485 (45W 7D 48L)
win rate vs bot:blackpurple-draw20-pts6: 0.395 (37W 5D 58L)
time: 64 s

=== model: data/experiments/L1/seed3/checkpoints/step_4235264.zip (PPO) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.263        4.01       1.256       0.518
restart              759       0.264        2.00       0.693       0.307
brew              152364       0.131        2.28       0.790       0.645
resolve                0           -           -           -           -
choice              3770       0.155        2.00       0.693       0.609
shop               18993       0.108       10.01       2.100       0.757
ruby                7570       0.044        2.76       1.002       0.876
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (34113 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          759       0.254        4.02       1.258       0.588
restart              137       0.210        2.00       0.693       0.365
brew               23882       0.082        2.08       0.724       0.770
resolve                0           -           -           -           -
choice               593       0.116        2.00       0.693       0.698
shop                3737       0.092        9.55       2.048       0.777
ruby                1890       0.079        2.94       1.076       0.802
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 3115
overall mean entropy: all decisions 0.081 (n=34113); two or more legal actions 0.089 (n=30998)
win rate vs bot:topchip-draw20-pts6: 0.670 (65W 4D 31L)
win rate vs bot:spendmost-draw20-pts6: 0.620 (60W 4D 36L)
win rate vs bot:blackpurple-draw20-pts6: 0.550 (54W 2D 44L)
time: 71 s
```

### S11

```
rules v2.3; entropy in nats over the legal actions

=== model: data/experiments/S11/seed0/checkpoints/step_962560.zip (PPO) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.157        4.01       1.256       0.608
restart              759       0.025        2.00       0.693       0.889
brew              152364       0.076        2.28       0.790       0.788
resolve                0           -           -           -           -
choice              3770       0.132        2.00       0.693       0.638
shop               18993       0.284       10.01       2.100       0.466
ruby                7570       0.058        2.76       1.002       0.792
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (32428 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          753       0.151        4.09       1.274       0.576
restart              139       0.015        2.00       0.693       0.935
brew               23003       0.073        2.23       0.767       0.799
resolve                0           -           -           -           -
choice               462       0.097        2.00       0.693       0.755
shop                3412       0.218        9.65       2.027       0.544
ruby                1662       0.032        2.94       1.074       0.866
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 2997
overall mean entropy: all decisions 0.082 (n=32428); two or more legal actions 0.090 (n=29431)
win rate vs bot:topchip-draw20-pts6: 0.525 (49W 7D 44L)
win rate vs bot:spendmost-draw20-pts6: 0.410 (41W 0D 59L)
win rate vs bot:blackpurple-draw20-pts6: 0.485 (47W 3D 50L)
time: 73 s

=== model: data/experiments/S11/seed1/checkpoints/step_962560.zip (PPO) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.303        4.01       1.256       0.381
restart              759       0.334        2.00       0.693       0.174
brew              152364       0.161        2.28       0.790       0.582
resolve                0           -           -           -           -
choice              3770       0.217        2.00       0.693       0.397
shop               18993       0.467       10.01       2.100       0.381
ruby                7570       0.154        2.76       1.002       0.579
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (34106 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          781       0.256        3.93       1.241       0.428
restart              119       0.282        2.00       0.693       0.286
brew               24690       0.103        2.10       0.730       0.721
resolve                0           -           -           -           -
choice               452       0.249        2.00       0.693       0.292
shop                3700       0.462        9.99       2.143       0.372
ruby                1310       0.137        2.92       1.068       0.638
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 3054
overall mean entropy: all decisions 0.140 (n=34106); two or more legal actions 0.153 (n=31052)
win rate vs bot:topchip-draw20-pts6: 0.440 (43W 2D 55L)
win rate vs bot:spendmost-draw20-pts6: 0.405 (38W 5D 57L)
win rate vs bot:blackpurple-draw20-pts6: 0.460 (44W 4D 52L)
time: 74 s

=== model: data/experiments/S11/seed2/checkpoints/step_962560.zip (PPO) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.215        4.01       1.256       0.667
restart              759       0.179        2.00       0.693       0.484
brew              152364       0.107        2.28       0.790       0.712
resolve                0           -           -           -           -
choice              3770       0.105        2.00       0.693       0.718
shop               18993       0.219       10.01       2.100       0.587
ruby                7570       0.000        2.76       1.002       1.000
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (35221 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          769       0.212        4.01       1.256       0.704
restart              116       0.131        2.00       0.693       0.621
brew               24822       0.078        2.09       0.725       0.794
resolve                0           -           -           -           -
choice               555       0.079        2.00       0.693       0.791
shop                4002       0.210        9.54       2.046       0.543
ruby                1924       0.000        2.95       1.077       1.000
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 3033
overall mean entropy: all decisions 0.085 (n=35221); two or more legal actions 0.094 (n=32188)
win rate vs bot:topchip-draw20-pts6: 0.635 (62W 3D 35L)
win rate vs bot:spendmost-draw20-pts6: 0.595 (58W 3D 39L)
win rate vs bot:blackpurple-draw20-pts6: 0.525 (50W 5D 45L)
time: 76 s

=== model: data/experiments/S11/seed3/checkpoints/step_962560.zip (PPO) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.138        4.01       1.256       0.712
restart              759       0.163        2.00       0.693       0.505
brew              152364       0.087        2.28       0.790       0.767
resolve                0           -           -           -           -
choice              3770       0.146        2.00       0.693       0.599
shop               18993       0.248       10.01       2.100       0.527
ruby                7570       0.057        2.76       1.002       0.836
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (33629 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          770       0.120        4.00       1.256       0.749
restart              122       0.143        2.00       0.693       0.508
brew               24075       0.081        2.19       0.766       0.780
resolve                0           -           -           -           -
choice               649       0.097        2.00       0.693       0.752
shop                3339       0.159       10.01       2.048       0.645
ruby                1817       0.073        2.88       1.049       0.786
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 2857
overall mean entropy: all decisions 0.083 (n=33629); two or more legal actions 0.091 (n=30772)
win rate vs bot:topchip-draw20-pts6: 0.575 (55W 5D 40L)
win rate vs bot:spendmost-draw20-pts6: 0.615 (61W 1D 38L)
win rate vs bot:blackpurple-draw20-pts6: 0.560 (53W 6D 41L)
time: 70 s
```

### B2

```
rules v2.3; entropy in nats over the legal actions

=== model: data/experiments/B2/seed0/model.pt (BC step-0 actor) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.139        4.01       1.256       0.737
restart              759       0.045        2.00       0.693       0.872
brew              152364       0.097        2.28       0.790       0.785
resolve                0           -           -           -           -
choice              3770       0.174        2.00       0.693       0.548
shop               18993       0.862       10.01       2.100       0.006
ruby                7570       0.035        2.76       1.002       0.874
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (33669 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          792       0.148        3.94       1.239       0.737
restart              111       0.064        2.00       0.693       0.847
brew               25102       0.104        2.27       0.789       0.772
resolve                0           -           -           -           -
choice               717       0.189        2.00       0.693       0.523
shop                3003       0.909        9.93       2.083       0.003
ruby                1170       0.043        2.79       1.012       0.856
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 2774
overall mean entropy: all decisions 0.168 (n=33669); two or more legal actions 0.183 (n=30895)
win rate vs bot:topchip-draw20-pts6: 0.425 (40W 5D 55L)
win rate vs bot:spendmost-draw20-pts6: 0.375 (35W 5D 60L)
win rate vs bot:blackpurple-draw20-pts6: 0.305 (29W 3D 68L)
time: 74 s

=== model: data/experiments/B2/seed1/model.pt (BC step-0 actor) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.161        4.01       1.256       0.708
restart              759       0.083        2.00       0.693       0.785
brew              152364       0.106        2.28       0.790       0.762
resolve                0           -           -           -           -
choice              3770       0.167        2.00       0.693       0.561
shop               18993       0.791       10.01       2.100       0.007
ruby                7570       0.033        2.76       1.002       0.875
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (33809 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          808       0.172        4.04       1.262       0.698
restart              108       0.089        2.00       0.693       0.796
brew               24905       0.104        2.24       0.779       0.771
resolve                0           -           -           -           -
choice               646       0.191        2.00       0.693       0.528
shop                3261       0.784       10.19       2.131       0.010
ruby                1314       0.060        2.79       1.012       0.807
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 2767
overall mean entropy: all decisions 0.162 (n=33809); two or more legal actions 0.177 (n=31042)
win rate vs bot:topchip-draw20-pts6: 0.420 (40W 4D 56L)
win rate vs bot:spendmost-draw20-pts6: 0.420 (39W 6D 55L)
win rate vs bot:blackpurple-draw20-pts6: 0.335 (32W 3D 65L)
time: 71 s

=== model: data/experiments/B2/seed2/model.pt (BC step-0 actor) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.147        4.01       1.256       0.730
restart              759       0.048        2.00       0.693       0.858
brew              152364       0.099        2.28       0.790       0.781
resolve                0           -           -           -           -
choice              3770       0.180        2.00       0.693       0.554
shop               18993       0.776       10.01       2.100       0.013
ruby                7570       0.052        2.76       1.002       0.829
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (33308 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          776       0.135        3.97       1.246       0.753
restart              127       0.059        2.00       0.693       0.835
brew               24680       0.104        2.25       0.783       0.775
resolve                0           -           -           -           -
choice               683       0.182        2.00       0.693       0.540
shop                3037       0.785       10.05       2.109       0.012
ruby                1228       0.062        2.78       1.011       0.808
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 2777
overall mean entropy: all decisions 0.158 (n=33308); two or more legal actions 0.173 (n=30531)
win rate vs bot:topchip-draw20-pts6: 0.430 (42W 2D 56L)
win rate vs bot:spendmost-draw20-pts6: 0.400 (39W 2D 59L)
win rate vs bot:blackpurple-draw20-pts6: 0.275 (26W 3D 71L)
time: 70 s

=== model: data/experiments/B2/seed3/model.pt (BC step-0 actor) ===

--- source: dataset data/datasets/rulebots/dataset.npz (205236 states) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice         4877       0.143        4.01       1.256       0.727
restart              759       0.061        2.00       0.693       0.831
brew              152364       0.121        2.28       0.790       0.739
resolve                0           -           -           -           -
choice              3770       0.152        2.00       0.693       0.596
shop               18993       0.863       10.01       2.100       0.004
ruby                7570       0.025        2.76       1.002       0.907
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 16903

--- source: own games, 100 per preset (300 games), seed 0, sampled (32248 decisions) ---
phase          decisions      mean_H  mean_legal   mean_logk    top>0.99
card                   0           -           -           -           -
card_choice          784       0.152        4.02       1.260       0.717
restart              135       0.077        2.00       0.693       0.793
brew               23868       0.116        2.26       0.783       0.761
resolve                0           -           -           -           -
choice               467       0.133        2.00       0.693       0.638
shop                3055       0.888       10.14       2.115       0.005
ruby                1168       0.035        2.80       1.019       0.900
game_over              0           -           -           -           -
unknown                0           -           -           -           -
left out (one legal action): 2771
overall mean entropy: all decisions 0.177 (n=32248); two or more legal actions 0.194 (n=29477)
win rate vs bot:topchip-draw20-pts6: 0.350 (33W 4D 63L)
win rate vs bot:spendmost-draw20-pts6: 0.365 (34W 5D 61L)
win rate vs bot:blackpurple-draw20-pts6: 0.365 (36W 1D 63L)
time: 68 s
```
