# R07 — 2Γ: C simulation για 3, 5, 6, 7, 9 bits (Α8)

- Ημερομηνία: 17/12/2026, 23:40–23:44, Vitis 2026.2 (`vitis-run --mode hls --csim`), τοπική συνεδρία, με `scripts/run_csim.ps1`.
- Σχέδια: `C:\Labs\askhsh6_ws\designs\b3`, `b5`, `b6`, `b7`, `b9` = αντίγραφα του `designs\D4` με μόνη αλλαγή `#define GAN_BITS <n>`
  στο `src\network.h` (diff). Τα pragmas δεν επηρεάζουν τη C simulation (R05: ίδιο `tb_output.txt` για base, D1, D2, D4).
- Ρυθμίσεις: το `hls_config.cfg` του gan_base (R01), μόνο οι διαδρομές αλλάζουν (`b*_hls_config.cfg`). Testbench: 20 εικόνες,
  μετρικές μόνο στο παραγόμενο μισό (392 pixels), PASS αν PSNR ≥ 30 dB, για BITS < 8 πάντα PASS με το NOTE.

## Όλα τα bits 3–10 (C simulation του testbench)

| GAN_BITS | LUT size | Max pixel error | MSE | PSNR | Τέλος | Πηγή |
|---|---|---|---|---|---|---|
| 3 | 32 | 255 | 4654.930 | 11.45 dB | NOTE, TEST PASSED | `b3_csim.log` |
| 4 | 64 | 255 | 3773.266 | 12.36 dB | NOTE, TEST PASSED | R04 `b4_csim.log` |
| 5 | 128 | 247 | 939.150 | 18.40 dB | NOTE, TEST PASSED | `b5_csim.log` |
| 6 | 256 | 209 | 339.621 | 22.82 dB | NOTE, TEST PASSED | `b6_csim.log` |
| 7 | 512 | 119 | 65.655 | 29.96 dB | NOTE, TEST PASSED | `b7_csim.log` |
| 8 | 1024 | 50 | 9.313 | 38.44 dB | TEST PASSED | R01, R05 |
| 9 | 2048 | 17 | 1.333 | 46.88 dB | TEST PASSED | `b9_csim.log` |
| 10 | 4096 | 6 | 0.564 | 50.62 dB | TEST PASSED | R04 `b10_csim.log` |

Όλα `CSim done with 0 errors`. Max error και PSNR ίδια με τον πίνακα του `F05 2C/README.md` (ΣΗΜΕΙΩΣΕΙΣ §7). Οι τιμές του
2Γ που ζητά η εκφώνηση (4, 8, 10 bits) είναι του notebook στην πλακέτα (ολόκληρη εικόνα 28×28, idx 10–12) και θα μετρηθούν εκεί.
