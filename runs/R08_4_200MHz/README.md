# R08 — 4: knn_200, ο κώδικας του knn_fx με clock 5 ns (200 MHz)

- Ημερομηνία: 12/12/2026. HLS component knn_200 (`designs\fx`), ρυθμίσεις όπως knn_fx εκτός από `clock=5ns`.
- C synthesis: **9575 κύκλοι**, estimated 3.650 ns (uncertainty 1.35 ns), Fmax 273.97 MHz, BRAM 44, DSP 32, FF 5285,
  LUT 10835, όλα τα loops II=1, χωρίς timing warnings. Package OK.
- Vivado `knn_opt_hw`: IP repository → `knn_200/calcDistancesHW/hls/impl`· Upgrade SUCCESS (Rev. 2114913023 → 2114913057,
  01:00:36, sub-IPs fpext και fsqrt_..._16 της έκδοσης 5 ns).
- PL0: ζητήθηκε 200 MHz, **πραγματική 187.499969 MHz** (`PSU__CRL_APB__PL0_REF_CTRL__ACT_FREQMHZ`, πηγή IOPLL). Η μετατροπή
  µs → κύκλοι γίνεται με 187.5 MHz.
- Bitstream (01:27, `design_1_wrapper_timing_summary_routed.rpt`): clk_pl_0 period 5.333 ns (187.512 MHz), **WNS 0.980 ns**,
  TNS 0, WHS 0.015 ns, «All user specified timing constraints are met», 0 CRITICAL WARNING. Placed: 5220 LUT (7.40%),
  6331 FF (4.49%), 20 BRAM tiles (9.26%), 63 DSP (17.50%). md5 του .bit: `bit_md5.txt`.

## Run στην πλακέτα (`uart_O0.txt`, 12/12/2026 01:56, knn_200_platform / knn_200_app, -O0)
- Platform από το `knn_200.xsa` (01:32)· το .bit μέσα στο xsa και στο platform έχει md5 `c15bbb026cff`, ίδιο με το impl_1.
  BSP και FSBL χωρίς error, `XPAR_XCALCDISTANCESHW_0_BASEADDR 0xa0000000`.
- Ρολόι PL0 στο platform: `assigned-clock-rates = <187499969>` (`pl.dtsi`), `PL0_REF_CTRL_DIVISOR0 = 0x8` (`psu_init.c`)·
  στο knn_fx_platform (100 MHz) `0xf` και `<99999985>`. Η πηγή (IOPLL) είναι λοιπόν ~1500 MHz· για 200 MHz χρειάζεται διαιρέτης 7.5.
- `HW total: 63878.4 us (62.38 us per call)` → **11696 κύκλοι** στα 187.5 MHz· estimation 9575 κύκλοι = 51.07 µs.
- `SW total: 1415510.5 us (1382.33 us per call)` (ίδιο με το R07), **Speedup 22.16x**, Correct = 1024, ίδιες 10 προτάσεις.
- Σε σχέση με το 2 (R07, 100 MHz, 107.19 µs): **1.72 φορές πιο γρήγορα**, ενώ το ρολόι είναι 1.875 φορές πιο γρήγορο. Η διαφορά
  είναι η σταθερή καθυστέρηση του host (flush/invalidate, εκκίνηση, polling): 107.19 − 95.56 = 11.63 µs στα 100 MHz και
  62.38 − 51.07 = 11.31 µs εδώ. Είναι χρόνος του ARM και δεν μικραίνει με το ρολόι του FPGA· γι' αυτό σε κύκλους του FPGA
  βγαίνει μεγαλύτερη (+2121 έναντι +1163).
- Με τον χρόνο του -O3 (R10, 137.45 µs) ο λόγος θα ήταν 137.45 / 62.38 = 2.20 (υπολογισμός, όχι μέτρηση).
