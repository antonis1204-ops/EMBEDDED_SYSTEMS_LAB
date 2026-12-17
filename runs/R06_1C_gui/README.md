# R06 — 1Γ: gan_D1 και gan_D2 στο GUI (εξερεύνηση, χωρίς bitstream)

- Ημερομηνία: 17/12/2026, 22:53–23:04, Vitis Unified IDE 2026.2, ο φοιτητής στο GUI (ΟΔΗΓΟΣ βήμα 2). Components `gan_D1`,
  `gan_D2` με τα αρχεία του `designs\D1`, `designs\D2` (R00), ρυθμίσεις όπως το gan_base (`D*_hls_config.cfg`· ίδια με του
  gan_base εκτός από τις διαδρομές).
- C simulation (`D*_csim.log`, έτρεξε πρώτη κατά λάθος, αντί για τη σύνθεση): και τα δύο `Max pixel error 50`, `PSNR 38.44 dB`,
  `TEST PASSED`, και το `tb_output.txt` έχει το ίδιο SHA-256 με του gan_base (R01) και του gan_D4 (R05).
- C synthesis (`D*_csynth.rpt`, `D*_csynth_full.rpt`, `D*.log`): το top report είναι ίδιο γραμμή προς γραμμή με της γραμμής
  εντολών (R02), εκτός από την ημερομηνία. D1 36063 κύκλοι (1 min 25 s), D2 1351 κύκλοι (2 min 2 s). Στο log του D2 οι 3 γραμμές
  `HLS 214-449 Partitioning array 'W1'/'W2'/'W3' … due to constant index`. Ανάλυση των loops και των μηνυμάτων: R02.
