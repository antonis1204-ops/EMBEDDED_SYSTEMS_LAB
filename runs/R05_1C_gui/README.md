# R05 — 1Γ: D1, D2, D6 στο GUI (εξερεύνηση, χωρίς bitstream)

- Ημερομηνία: 11/12/2026. Ο φοιτητής έφτιαξε στο Vitis 2026.2 τα components knn_D1, knn_D2, knn_D6 με τα αρχεία του
  `C:\Labs\askhsh5_ws\designs\D*` (F06, ίδια με R02), part/ρολόι/ip_catalog και τις 4 γραμμές της F01 σ.3. C SIMULATION και
  C SYNTHESIS.
- Αρχεία: `D*_hls_config.cfg`, `D*_csim.log`, `D*_csynth_full.rpt`.
- Στο knn_D1 το πρώτο config είχε `tb.file=.../calcDist.h` αντί για `dataset.h`· διορθώθηκε μετά τη σύνθεση (δεν επηρεάζει:
  ο testbench κάνει `#include "../src/dataset.h"` και τα tb αρχεία δεν συντίθενται). Το αρχείο εδώ είναι το διορθωμένο.

| | C sim | Κύκλοι | COMPUTE | Πρόβλημα (log) | BRAM | DSP |
|---|---|---|---|---|---|---|
| D1 | 1024/1024 | 66639 | II=1 (flatten, 32768), Issue Timing, slack −18.88 | 200-886 (fadd `sum`, 12.653 ns), 200-871 (26.182 ns), Fmax 38.19 MHz | 69 | 7 |
| D2 | 1024/1024 | 36064 | II=2, Resource Limitation | 200-448 (RAM_1WnR:data_hw_tmp) | 882 (204%) | 112 |
| D6 | 1024/1024 | 35025 | II=1 σε όλα τα loops, χωρίς Issue | κανένα WARNING HLS· Fmax 136.99 MHz | 74 (17%) | 224 (62%) |

Ίδια αποτελέσματα με τη γραμμή εντολών (R02).
