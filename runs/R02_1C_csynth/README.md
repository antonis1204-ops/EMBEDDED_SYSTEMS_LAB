# R02 — 1Γ: C synthesis των D1–D4 από τη γραμμή εντολών

- Ημερομηνία: 17/12/2026, 22:16–22:25, Vitis 2026.2 (`v++ -c --mode hls`), τοπική συνεδρία, με `scripts/run_csynth.ps1`
  (σειρά D4, D3, D2, D1, ένα τη φορά).
- Ρυθμίσεις: το `hls_config.cfg` του gan_base (R01) αυτούσιο, μόνο οι διαδρομές των αρχείων αλλάζουν (`<σχέδιο>_hls_config.cfg`).
  10 ns, uncertainty προεπιλογή, οι 4 γραμμές της F01 σ.4. Το GUI τρέχει την ίδια εντολή για τη C SYNTHESIS
  (`gan_base\forward_propagation\logs\forward_propagation.steps.log`: `v++.exe -c --mode hls --config … --work_dir forward_propagation`).
- Πηγές: `C:\Labs\askhsh6_ws\designs\D1`–`D4` (R00: F05 `1G/D*/network.cpp` χωρίς τα σχόλιά της).
- Αρχεία: `<σχέδιο>_csynth.rpt/.xml` (top), `<σχέδιο>_csynth_full.rpt` (με τα loops και το Bind Op Report), `<σχέδιο>.log`
  (`hls_compile.log`), `<σχέδιο>_vpp_stdout.txt`.

## Αποτελέσματα (top report· base = R01)

| Σχέδιο | Pragmas | Κύκλοι | Est. clock | BRAM_18K | DSP | FF | LUT | Διάρκεια |
|---|---|---|---|---|---|---|---|---|
| base | κανένα | 70995 | 7.300 ns | 30 (6%) | 2 (~0%) | 2155 (1%) | 3409 (4%) | 1.3 min (GUI) |
| D1 | PIPELINE στα εσωτερικά loops | 36063 | 7.300 ns | 30 (6%) | 3 (~0%) | 2305 (1%) | 3976 (5%) | 1.2 min |
| D2 | PIPELINE στα εξωτερικά loops | 1351 | 7.300 ns | 90 (20%) | 80 (22%) | 5867 (4%) | 10480 (14%) | 2.4 min |
| D3 | D2 + ARRAY_PARTITION complete, UNROLL στο layer_1_act | 1262 | 7.300 ns | 90 (20%) | 80 (22%) | 5952 (4%) | 9796 (13%) | 2.1 min |
| D4 | D3 + UNROLL factor 2 (4 στο read_input) + cyclic | **576** | 7.300 ns | 169 (39%) | 130 (36%) | 6292 (4%) | 16747 (23%) | 2.6 min |

Σε όλα `Estimated Fmax: 136.99 MHz`, interval = latency + 1, καμία στήλη «Issue Type» (χωρίς timing ή II violation). Στο
`_csynth_full.rpt` τα σύνολα των LUT είναι κατά 2 μεγαλύτερα (10482, 9798, 16749 για D2, D3, D4).

## Loops (από το `_csynth_full.rpt`· Iteration latency / II / Trip count / Latency)

| Loop | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| read_input | 5 / 1 / 392 / 395 | 5 / 1 / 392 / 395 | 5 / 1 / 392 / 395 | 5 / 1 / 98 / 101 |
| layer_1 | flattened `layer_1_VITIS_LOOP_56_1`: 2 / 1 / 11760 / 11760 | 2 / 1 / 392 / 392 | 2 / 1 / 392 / 392 | 2 / 1 / 196 / 196 |
| layer_1_act | 2 / 1 / 30 / 30 | 2 / 1 / 30 / 30 | ξεδιπλωμένο (UNROLL) | ξεδιπλωμένο (UNROLL) |
| layer_2 | flattened `layer_2_VITIS_LOOP_73_2`: 5 / 1 / 1500 / 1503 | 3 / 1 / 50 / 51 | 2 / 1 / 50 / 50 | 2 / 1 / 50 / 50 |
| layer_3 | όχι pipeline: 57 / - / 392 / 22344, εσωτερικό `VITIS_LOOP_84_3` 2 / 1 / 50 / 50 | 5 / 1 / 392 / 395 | 5 / 1 / 392 / 395 | 5 / 1 / 196 / 199 |

Σε όλα τα pipelined loops: `HLS 200-1470 Pipelining result : Target II = 1, Final II = 1`.

## Τι δείχνουν τα logs
- **D1**: το εργαλείο ένωσε (flatten) το εσωτερικό loop με το εξωτερικό στα `layer_1` και `layer_2` (ένα loop 11760 και 1500
  επαναλήψεων με II = 1): `HLS 200-2259 Flattening a loop nest with inner loop 'VITIS_LOOP_56_1' … and outer loop 'layer_1' …
  successfully` και το ίδιο για `VITIS_LOOP_73_2` / `layer_2`. Για το `layer_3` το log δεν γράφει κανένα μήνυμα flatten: το
  εξωτερικό `layer_3` (χωρίς PIPELINE στο D1) ξεκινά 392 φορές το pipelined εσωτερικό `VITIS_LOOP_84_3` (57 κύκλοι η καθεμία). Η αιτία
  δεν φαίνεται στο log (διόρθωση 18/12: είχε γραφτεί ως αιτία ο κώδικας μετά το εσωτερικό loop, όμως και το `layer_2` έχει κώδικα
  μετά το εσωτερικό του loop και ενώθηκε). Κάθε επανάληψη των pipelined εσωτερικών loops κάνει έναν πολλαπλασιασμό και μία
  πρόσθεση, με II = 1: 36063 κύκλοι.
- **D2**: το PIPELINE στα εξωτερικά loops ξεδίπλωσε πλήρως τα εσωτερικά (`HLS 214-291 Loop 'VITIS_LOOP_57_1' is marked as complete
  unroll implied by the pipeline pragma`, factor 30, 30, 50). Μετά το εργαλείο **χώρισε μόνο του τους πίνακες των βαρών**:
  `HLS 214-449 Partitioning array 'W1' dimension 2 due to constant index.` (το ίδιο για `W2` και `W3` στη dimension 1) και
  `HLS 214-248 Applying array_partition to 'W1': Complete partitioning on dimension 2.` Έτσι όλα τα loops πέτυχαν II = 1
  χωρίς δικό μας ARRAY_PARTITION. Η F05 περίμενε II 15–30 και μήνυμα για θύρες μνήμης (ΣΗΜΕΙΩΣΕΙΣ §7)· δεν βγήκε, παρά το
  `syn.array_partition.throughput_driven=off`.
- **D3**: ίδιοι πόροι με το D2 (90 BRAM, 80 DSP). Τα ARRAY_PARTITION των `W1`–`W3` είναι αυτά που το D2 έκανε ήδη μόνο του.
  Η διαφορά 1351 → 1262: στα modules των loops το `layer_1_act` (32 κύκλοι στο D2) εξαφανίζεται, γιατί ξεδιπλώθηκε
  (`Unrolling loop 'layer_1_act' … completely with a factor of 30`), και το `layer_2` πέφτει 53 → 52 (άθροισμα των modules
  1273 → 1240)· οι υπόλοιποι 56 κύκλοι είναι έξω από τα modules (1351 − 1273 = 78 στο D2, 1262 − 1240 = 22 στο D3), χωρίς
  εξήγηση στο log. `WARNING: [HLS 214-510] Ignoring array_partition
  pragma/directive on variable 'layer_1_out' because the variable is dead code (not used).`
- **D4**: `Unrolling loop 'layer_1' … partially with a factor of 2`, το ίδιο για `layer_3` και factor 4 για `read_input`·
  `Applying array_partition to 'W1': Cyclic partitioning with factor 2 on dimension 1. Complete partitioning on dimension 2.`,
  `'W3': Complete partitioning on dimension 1. Cyclic partitioning with factor 2 on dimension 2.`, `'xbuf': Cyclic partitioning with
  factor 4`. Το ίδιο warning 214-510 για το `layer_1_out`. Μισές επαναλήψεις στα `layer_1` και `layer_3` (196), τέταρτο στο
  `read_input` (98), όλα με II = 1.
- Σε όλα: `HLS 214-115 Multiple burst reads of length 98 and bit width 128` και `… burst writes of length 98 and bit width 128`
  στο bundle `gmem` (392 float σε 98 μεταφορές των 128 bit), `SYNCHK 200-23` στη γραμμή `xbuf[i] = x[i];`, `RTGEN 206-101`.

## Επιλογή για την πλακέτα (Α3)
Όλα πιάνουν το ρολόι (7.300 ns < 10 ns) και χωρούν (το πολύ 39% BRAM, 36% DSP). Τους λιγότερους κύκλους έχει το **D4 (576)**.
