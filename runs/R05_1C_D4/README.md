# R05 — 1Γ (και 1Δ): gan_D4, το τελικό σχέδιο, στο GUI (C simulation, C synthesis, PACKAGE)

- Ημερομηνία: 17/12/2026, ~22:45–22:55, Vitis Unified IDE 2026.2, ο φοιτητής στο GUI.
- Σχέδιο: `designs\D4` (R00· F05 `1G/D4_unroll2/network.cpp` χωρίς τα σχόλιά της). Επιλογή κατά την Α3 από το R02: τους
  λιγότερους κύκλους (576), ρολόι 7.300 ns < 10 ns, χωρά (39% BRAM, 36% DSP).
- Ρυθμίσεις: όπως το gan_base (R01), μόνο `designs/D4` στις διαδρομές (`hls_config.cfg` εδώ).

## C simulation (`forward_propagation_csim.log`)
```
BITS = 8, LUT size = 1024, images = 20
Max pixel error (0..255) : 50
MSE (0..255)             : 9.313
PSNR (generated pixels)  : 38.44 dB
TEST PASSED
INFO: [SIM 1] CSim done with 0 errors.
```
Το `tb_output.txt` (20 εικόνες × 392 τιμές SW και HW) έχει το ίδιο SHA-256 με του gan_base (R01): τα pragmas δεν άλλαξαν καμία
τιμή. Διάρκεια 36 s.

## C synthesis (`forward_propagation_csynth.rpt`, `forward_propagation_csynth_full.rpt`, `hls_compile.log`)
Ίδια με το D4 της γραμμής εντολών (R02): το top report είναι ίδιο γραμμή προς γραμμή εκτός από την ημερομηνία και τις
διαδρομές, και το πλήρες report διαφέρει μόνο στη σχετική διαδρομή των αρχείων (`../designs/D4` αντί για `../../designs/D4`) και
στο πλάτος των στηλών που προκύπτει από αυτήν. 576 κύκλοι (5.760 us), interval 577, estimated 7.300 ns, BRAM_18K 169 (39%),
DSP 130 (36%), FF 6292 (4%), LUT 16747 (23%). Loops και μηνύματα: R02. Διάρκεια 3 min 27 s (με το bitstream 1 να τρέχει).

## PACKAGE (`hls_run_package.log`)
`Generated output file forward_propagation/forward_propagation.zip`, 50 s, χωρίς ERROR. IP
`C:\Labs\askhsh6_ws\gan_D4\forward_propagation\hls\impl\ip\component.xml` και driver
`...\ip\drivers\forward_propagation_v1_0\src\xforward_propagation_hw.h`. Αυτό το `impl` μπαίνει στο IP repository του `gan_opt_hw`.
