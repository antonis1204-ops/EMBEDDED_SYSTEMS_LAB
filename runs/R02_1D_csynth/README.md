# R02 — 1Δ (και 1Γ): C synthesis των base, D1–D7 από τη γραμμή εντολών

- Ημερομηνία: 11/12/2026, Vitis 2026.2 (v++ -c --mode hls), τοπική συνεδρία, με `scripts/run_csynth.ps1`.
- Ρυθμίσεις: το `hls_config.cfg` του knn_base (R01) αυτούσιο, μόνο οι διαδρομές των αρχείων αλλάζουν (`<σχέδιο>_hls_config.cfg`).
  10 ns, uncertainty προεπιλογή, οι 4 γραμμές της F01 σ.3.
- Πηγές: `C:\Labs\askhsh5_ws\designs\<σχέδιο>`· base = `Source_codes/01`, D1–D7 = `material/F06_ex5_solutions/1C_pragmas/designs/`.
- Έλεγχος ρυθμίσεων: το base από τη γραμμή εντολών δίνει 539730/572498, ίδιο με το GUI (R01).
- Μόνο C synthesis· όχι C simulation (τα D1–D7 πέρασαν τον testbench με g++, ΣΗΜΕΙΩΣΕΙΣ §5).
- Αρχεία: `<σχέδιο>_csynth.rpt/.xml` (top), `<σχέδιο>_csynth_full.rpt` (με τα loops/II, που στο 2026.2 είναι σε υπο-modules),
  `<σχέδιο>.log` (hls_compile.log), `results.csv` (cycles = worst-case latency· D0 = base).

## Αποτελέσματα

| Σχέδιο | Κύκλοι | Est. clock (ns) | BRAM | DSP | FF | LUT | II του COMPUTE_DISTS |
|---|---|---|---|---|---|---|---|
| D0 base | 539730–572498 | 7.300 | 69 (15%) | 5 | 2724 | 2883 | όχι pipeline (13 ανά εσωτερική επανάληψη) |
| D1 | 66639 | **26.182** | 69 | 7 | 2803 | 3596 | 1 (loop flattened, 32768 επαναλήψεις), αλλά **timing** |
| D2 | 36064 | 7.300 | **882 (204%)** | 112 | 18614 | 15609 | **2** (Resource Limitation) |
| D3 | 35024 | 7.300 | **458 (106%)** | 224 | 28071 | 22190 | 1 |
| D4 | 35024 | 7.300 | 202 (46%) | 224 | 28078 | 22373 | 1 |
| D5 | 35024 | 7.300 | 74 (17%) | 224 | 26258 | 21787 | 1 |
| D6 | 35025 | 7.300 | 74 (17%) | 224 | 27127 | 22055 | 1 |
| D7 | **9681** | 7.300 | 76 (17%) | 224 | 27610 | 21913 | 1 |

Σε όλα τα D1–D7 τα LOAD_DATA_HW_TMP, LOAD_MOVIE_TMP, WRITE_DISTS έχουν II = 1. Στα D1–D6 το LOAD_DATA_HW_TMP κάνει 32768
επαναλήψεις (1 float ανά κύκλο) και κρατά ~32771 από τους ~35000 κύκλους. Στο D7 (unroll 4) κάνει 8192 και το WRITE_DISTS 256.

## Τα προβλήματα, από τα logs (για το «τι προβλήματα» της 1Γ)
- **D1**: το εργαλείο ένωσε (flatten) τα δύο loops του COMPUTE σε ένα των 32768 και πέτυχε II = 1, αλλά βάζοντας την πρόσθεση
  `sum +=` σε έναν κύκλο: `HLS 200-886 Cannot meet target clock period in 'fadd' operation ('sum', calcDist.cpp:40)
  (combination delay: 12.653 ns) to honor II constraint (II=1)` και `HLS 200-871 Estimated clock period (26.182 ns) exceeds
  the target`. Estimated Fmax 38.19 MHz. Η εξάρτηση του `sum` από την προηγούμενη επανάληψη φαίνεται ως παραβίαση του
  ρολογιού. (Η F06 περίμενε II > 1 εδώ· στο 2026.2 το πρόβλημα βγαίνει ως timing.)
- **D2**: `HLS 200-448 Lower bound of II is 2 due to multiple operations accessing core:RAM_1WnR:data_hw_tmp`. Το εργαλείο
  αντιγράφει τη μνήμη για να δώσει περισσότερες θύρες ανάγνωσης (RAM_1WnR, 870 BRAM για το data_hw_tmp) και φτάνει 204%:
  το σχέδιο δεν χωράει στη συσκευή, και πάλι II = 2.
- **D3** (block 4): II = 1 ήδη, πάλι με RAM_1WnR (4 x 112 BRAM), 106%: δεν χωράει. D4 χωράει (46%). D5 και D6: 74 BRAM.
- D5 ≈ D6 στους κύκλους (35024/35025)· το D5 έχει λίγο λιγότερα FF/LUT.

## D6 ή D7
D7: 9681 κύκλοι έναντι 35025 του D6 (3.6 φορές λιγότεροι), με +2 BRAM, +483 FF, −142 LUT, ίδια DSP. Κερδίζει το D7, άρα τα
pragmas του D7 μένουν στο 2 (`fx`) και στο 4α. Η μέτρηση στην πλακέτα θα το επιβεβαιώσει.
