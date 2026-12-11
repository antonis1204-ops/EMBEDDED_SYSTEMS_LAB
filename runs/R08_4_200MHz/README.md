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
