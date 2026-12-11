# R07 — 2: knn_fx, fixed point INT 10 / DEC 2 (C sim, C synthesis, package, bitstream)

- Ημερομηνία: 12/12/2026. HLS component knn_fx (`designs\fx` = F06 `2_fixed_point`, pragmas του D7), ρυθμίσεις όπως knn_base.
- C simulation (`calcDistancesHW_csim.log`): Correct = 1024, Score = 1.000000, MaxAbsError = 0.
- C synthesis: **9556 κύκλοι** (D7: 9681), estimated 7.300 ns, BRAM 44, DSP 32, FF 3746, LUT 10820, όλα τα loops II=1.
- Vivado `knn_opt_hw`: IP repository → `knn_fx/calcDistancesHW/hls/impl`· Upgrade (`ip_upgrade.log`: SUCCESS,
  Rev. 2114912916 → 2114913023)· block design αλλιώς ίδιο (PL0 100 MHz).
- Bitstream (`design_1_wrapper_timing_summary_routed.rpt`): **WNS 1.665 ns**, TNS 0, WHS 0.011 ns, timing met.
  Placed: 6715 LUT (9.52%), 5730 FF (4.06%), 16.5 BRAM tiles (7.64%), 63 DSP (17.50%). D7: 17343 / 25913 / 36 / 224.
- Export Hardware: `knn_opt_hw\knn_fx.xsa`. md5 του .bit: `bit_md5.txt`.

## Run στην πλακέτα
- (εκκρεμεί: knn_fx_platform / knn_fx_app, -O0)
