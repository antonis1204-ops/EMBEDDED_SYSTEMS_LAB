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
## Run στην πλακέτα (`uart_O0.txt`, 12/12/2026 01:22, knn_fx_platform / knn_fx_app, -O0)
- Platform από το `knn_fx.xsa`· το .bit του platform έχει md5 `346cf985de90`, ίδιο με το `bit_md5.txt`. BSP και FSBL χωρίς error,
  `XPAR_XCALCDISTANCESHW_0_BASEADDR 0xa0000000`. Host: τα αρχεία του `designs\host` (το IP δέχεται `float *`, όπως στο D7).
- `HW total: 109760.4 us (107.19 us per call)` → **10719 κύκλοι** στα 100 MHz· estimation 9556 (+1163 κύκλοι, +12%).
- `SW total: 1415537.5 us (1382.36 us per call)`, **Speedup 12.90x**, Correct = 1024. Οι 10 προτάσεις ίδιες με του D7.
- Σύγκριση με το D7 (R06): 10843 → 10719 κύκλοι (−124), estimation 9681 → 9556 (−125). Η επιπλέον καθυστέρηση της πλακέτας
  (flush/invalidate, εκκίνηση, polling) είναι ίδια και στα δύο, 1162–1163 κύκλοι.
- Γιατί ο χρόνος σχεδόν δεν αλλάζει (full rpt): το LOAD_DATA_HW_TMP μένει 8192 επαναλήψεις (8193 → 8195 κύκλοι, 86% του
  συνόλου)· αλλάζει μόνο το COMPUTE_DISTS, 1168 → 1041 κύκλοι (pipeline depth 146 → 19). Το κέρδος του fixed point είναι
  στους πόρους: placed LUT 17343 → 6715, FF 25913 → 5730, BRAM tiles 36 → 16.5, DSP 224 → 63.
