# R04 — 2: C simulation για INT_BITS/DEC_BITS

- Ημερομηνία: 11/12/2026, Vitis 2026.2 (`vitis-run --mode hls --csim`), τοπική συνεδρία, με `scripts/run_csim.ps1`.
- Ρυθμίσεις: το `hls_config.cfg` του knn_base (R01), μόνο οι διαδρομές αλλάζουν (`<δοκιμή>_hls_config.cfg`).
- Κώδικας: `calcDist.cpp` = `material/F06_ex5_solutions/2_fixed_point/calcDist.cpp` (κώδικας 02 + pragmas D7· τα pragmas δεν
  επηρεάζουν τη C simulation). `calcDist.h` = `.../2_fixed_point/bit_tests/calcDist_INTx_DECy.h` (διαφέρουν από το
  `calcDist.h` του 2 μόνο στα `INT_BITS`/`DEC_BITS`). Testbench και dataset δοσμένα.

| INT/DEC | Correct | MaxAbsError | Αποτέλεσμα | Τέλος του log |
|---|---|---|---|---|
| 16/8 | 1024 | 0 | PASS | `CSim done with 0 errors` |
| 10/2 | 1024 | 0 | PASS | `CSim done with 0 errors` |
| 9/2 | 1024 | 0 | PASS | `CSim done with 0 errors` |
| 8/2 | 142 | 16 | FAIL | `ERR: [SIM 100] 'csim_design' failed: nonzero return value.` |
| 10/1 | 1 | 0.118402 | FAIL | `ERR: [SIM 100] 'csim_design' failed: nonzero return value.` |

Συμφωνεί με την πρόβλεψη (ΣΗΜΕΙΩΣΕΙΣ §5: PASS, PASS, PASS, FAIL, FAIL) και με την εξομοίωση σε Python (8/2: 142/1024).

## Τι φαίνεται στις προτάσεις (`*_csim.log`)
- 16/8, 10/2, 9/2: οι 10 προτάσεις ίδιες με το float (Jurassic Park 10.7121 … E.T. 12.3996).
- 8/2 (overflow): τελείως λάθος λίστα, π.χ. `0. Liar Liar (1997), with distance of 0`. MaxAbsError 16: τα αθροίσματα πάνω
  από το όριο των 8 ακέραιων bits αναδιπλώνονται.
- 10/1 (quantization): οι ταινίες σχεδόν ίδιες, αλλά οι αποστάσεις μετακινούνται λίγο (Jurassic Park 10.7935 αντί 10.7121) και
  τα Batman / Wizard of Oz ισοψηφούν στο 12.2474 και αλλάζουν σειρά (6↔7). Μόνο 1 από τις 1024 αποστάσεις είναι ακριβής.
