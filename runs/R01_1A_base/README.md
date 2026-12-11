# R01 — 1Α: knn_base (χωρίς βελτιστοποιήσεις)

- Ημερομηνία: 11/12/2026, Vitis Unified IDE 2026.2 (Build 6713330), Windows 10, τοπική συνεδρία.
- Σχέδιο: `Source_codes/01` (calcDist.cpp, calcDist.h) με `Source_codes/tb_files` (tb_calcDist.cpp, dataset.h), αυτούσια.
- Part `xczu3eg-sfvc784-2-e`, ρολόι 10 ns, uncertainty προεπιλογή (2.70 ns), `ip_catalog`, και οι 4 γραμμές της F01 σ.3
  (`hls_config.cfg` εδώ).
- Τρέξαμε στο GUI: C SIMULATION (όλα τα checkbox κενά), μετά C SYNTHESIS (προεπιλογές).

## C simulation (`calcDistancesHW_csim.log`)
`Correct = 1024, Score = 1.000000, MaxAbsError = 0`, `CSim done with 0 errors`. Οι 10 προτάσεις ίδιες με την F01 σ.9.
Μόνο warning: `__GMP_LIBGMP_DLL macro redefined` από το `gmp.h` του Vitis (όχι από τον κώδικα).

## C synthesis (`calcDistancesHW_csynth.rpt`)
Estimated clock 7.300 ns (target 10.00 ns, uncertainty 2.70 ns).

| Latency (κύκλοι) min | max | Απόλυτο min | max | Interval min | max | Pipeline |
|---|---|---|---|---|---|---|
| 539730 | 572498 | 5.397 ms | 5.725 ms | 539731 | 572499 | no |

| Loop | Latency min | max | Iteration latency | II | Trip count | Pipelined |
|---|---|---|---|---|---|---|
| LOAD_DATA_HW_TMP | 100352 | 133120 | 98 ~ 130 | - | 1024 | no |
| + VITIS_LOOP_20_1 | 96 | 128 | 3 ~ 4 | - | 32 | no |
| LOAD_MOVIE_TMP | 64 | 64 | 2 | - | 32 | no |
| COMPUTE_DISTS | 436224 | 436224 | 426 | - | 1024 | no |
| + VITIS_LOOP_33_2 | 416 | 416 | 13 | - | 32 | no |
| WRITE_DISTS | 3072 | 3072 | 3 | - | 1024 | no |

| Πόροι | BRAM_18K | DSP | FF | LUT | URAM |
|---|---|---|---|---|---|
| Total | 69 | 5 | 2724 | 2883 | 0 |
| Available | 432 | 360 | 141120 | 70560 | 0 |
| % | 15 | 1 | 1 | 4 | 0 |

Instances: `faddfsub` (latency 4, 2 DSP), `fmul` (latency 3, 3 DSP), `fsqrt` (latency 8, 0 DSP), `gmem_m_axi` (8 BRAM),
`control_s_axi`. Memory: `data_hw_tmp` 58 BRAM (32768 x 32 bit), `dists_hw_tmp` 2, `movie_tmp` 1.

## Ποιο loop θέλει τους περισσότερους κύκλους
`COMPUTE_DISTS`: 436224 κύκλοι = 1024 x 426, δηλαδή 76% του max latency (436224 / 572498). Το εσωτερικό loop κάνει
32 x 13 = 416 κύκλους· οι 13 κύκλοι μιας επανάληψης ταιριάζουν με ανάγνωση + fsub (4) + fmul (3) + fadd (4) σε σειρά,
χωρίς pipeline. Τα υπόλοιπα 10 της εξωτερικής επανάληψης περιλαμβάνουν το fsqrt (8).
Δεύτερο: `LOAD_DATA_HW_TMP` (100352–133120), όπου το min/max εξαρτάται από τον χρόνο απόκρισης της μνήμης στο AXI.
