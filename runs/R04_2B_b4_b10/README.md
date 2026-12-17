# R04 — 2Β: b4 και b10 (C simulation, C synthesis, PACKAGE από τη γραμμή εντολών)

- Ημερομηνία: 17/12/2026, 22:27–22:35, Vitis 2026.2, τοπική συνεδρία, με `scripts/run_csim.ps1`, `run_csynth.ps1`,
  `run_package.ps1` (ίδιες εντολές με το GUI: `vitis-run --mode hls --csim`, `v++ -c --mode hls`, `vitis-run --mode hls --package`).
- Σχέδια (Α5): `C:\Labs\askhsh6_ws\designs\b4` και `b10` = αντίγραφα του `designs\D4` (τελικό του 1Γ κατά την Α3, R02) με
  `#define GAN_BITS 4` ή `10` στο `src\network.h`· το diff με το D4 δείχνει μόνο αυτή τη γραμμή.
- Ρυθμίσεις: το `hls_config.cfg` του gan_base (R01), μόνο οι διαδρομές αλλάζουν (`b4_hls_config.cfg`, `b10_hls_config.cfg`).
- IP: `C:\Labs\askhsh6_ws\cli\b4\forward_propagation\hls\impl\ip` και `...\cli\b10\...` (`component.xml`, `xilinx.com:hls:
  forward_propagation:1.0`, driver `xforward_propagation_hw.h`). Αυτά τα `impl` μπαίνουν στο IP repository των `gan_b4_hw` και
  `gan_b10_hw`.

## C simulation (`b4_csim.log`, `b10_csim.log`, 20 εικόνες, μόνο το παραγόμενο μισό)
```
BITS = 4, LUT size = 64, images = 20
Max pixel error (0..255) : 255
MSE (0..255)             : 3773.266
PSNR (generated pixels)  : 12.36 dB
NOTE: BITS < 8, quality check reported only (expected degradation)
TEST PASSED
```
```
BITS = 10, LUT size = 4096, images = 20
Max pixel error (0..255) : 6
MSE (0..255)             : 0.564
PSNR (generated pixels)  : 50.62 dB
TEST PASSED
```
Ίδια με τον έλεγχο της F05 με g++ (ΣΗΜΕΙΩΣΕΙΣ §7). Και τα δύο `CSim done with 0 errors`.

## C synthesis (top report)

| Σχέδιο | Κύκλοι | Est. clock | BRAM_18K | DSP | FF | LUT | Διάρκεια |
|---|---|---|---|---|---|---|---|
| b4 (4 bit) | 577 | 7.300 ns | 42 (9%) | 123 (34%) | 5816 (4%) | 15148 (21%) | 2.4 min |
| D4 (8 bit, R02) | 576 | 7.300 ns | 169 (39%) | 130 (36%) | 6292 (4%) | 16747 (23%) | 2.6 min |
| b10 (10 bit) | 576 | 7.300 ns | 175 (40%) | 190 (52%) | 6984 (4%) | 14073 (19%) | 2.8 min |

Loops (iteration latency / II / trip count / latency): `read_input` 5/1/98/101, `layer_1` 2/1/196/196, `layer_3` 5/1/196/199
και στα δύο· `layer_2` 3/1/50/51 στο b4, 2/1/50/50 στο b10. Όλα `Final II = 1`, `Estimated Fmax: 136.99 MHz`, το ίδιο warning
214-510 για το `layer_1_out` με το D4.

## PACKAGE (`b4_package.log`, `b10_package.log`)
`Generated output file forward_propagation/forward_propagation.zip`, 0 ERROR, 44 s και 41 s.
