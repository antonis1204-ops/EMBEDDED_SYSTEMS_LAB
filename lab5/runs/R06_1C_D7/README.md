# R06 — 1Γ: D7 (C sim, C synthesis, package, bitstream)

- Ημερομηνία: 11–12/12/2026. HLS component knn_D7 (`designs\D7` = F06 D7), ρυθμίσεις όπως knn_base.
- C simulation (`calcDistancesHW_csim.log`): Correct = 1024, MaxAbsError = 0, CSim done with 0 errors (πρώτη φορά στο Vitis).
- C synthesis: **9681 κύκλοι**, estimated 7.300 ns, Fmax 136.99 MHz, BRAM 76, DSP 224, FF 27610, LUT 21913. Loops:
  LOAD_DATA_HW_TMP 8192 επαναλήψεις II=1 (8195), LOAD_MOVIE_TMP 32 (34), COMPUTE_DISTS 1024 II=1 (1170), WRITE_DISTS 256 (259).
  Log: `HLS 214-115 Multiple burst reads of length 8192 and bit width 128 in loop 'LOAD_DATA_HW_TMP'`.
- Package: IP xilinx.com:hls:calcDistancesHW:1.0, Data width 128.
- Vivado: `knn_base_hw` → Save As `knn_opt_hw`· IP repository → `knn_D7/calcDistancesHW/hls/impl`· Report IP Status →
  Upgrade (`ip_upgrade.log`: SUCCESS, Rev. 2114912810 → 2114912916)· το block design αλλιώς ίδιο (PL0 100 MHz, HPM0, HP0).
- Bitstream (`design_1_wrapper_timing_summary_routed.rpt`): **WNS 4.515 ns**, TNS 0, WHS 0.010 ns, «All user specified timing
  constraints are met». Χωρίς ERROR/CRITICAL WARNING. Placed: 17343 LUT (24.58%), 25913 FF (18.36%), 36 BRAM tiles (16.67%),
  224 DSP (62.22%).

## Run στην πλακέτα (`uart_O0.txt`, 12/12/2026 00:34, knn_D7_platform / knn_D7_app, -O0)
- Platform από το `design_1_wrapper.xsa` του knn_opt_hw (το .bit του platform έχει ίδιο md5 με το impl_1 του D7).
- `HW total: 111029.7 us (108.43 us per call)` → **10843 κύκλοι** στα 100 MHz· estimation 9681 (+12%, ο χρόνος του main.cpp
  περιλαμβάνει flush/invalidate της cache, εκκίνηση και polling).
- `SW total: 1415524.0 us (1382.35 us per call)`, **Speedup 12.75x**, Correct = 1024. Οι 10 προτάσεις ίδιες με την F01 σ.9.
- Σε σχέση με το base (R03, 549046 κύκλοι): 50.6 φορές λιγότεροι κύκλοι.
