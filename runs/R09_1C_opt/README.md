# R09 — 1Γ: gan_opt_hw στο Vivado (bitstream 2, τελικό σχέδιο D4)

- Ημερομηνία: 17/12/2026, Vivado 2026.2, ο φοιτητής στο GUI (Α6, όπως `lab5/runs/R06_1C_D7`).
- Πριν από το Save As: Export Hardware του `gan_base_hw` σε `gan_base.xsa` (R03).
- `gan_base_hw` → File → Project → Save As → `C:\Labs\askhsh6_ws\vivado\gan_opt_hw`. IP repository → `$PPRDIR/../../gan_D4/
  forward_propagation/hls/impl` (R05). Report IP Status → Upgrade Selected (`ip_upgrade.log`): «SUCCESS in the upgrade of
  design_1_forward_propagation_0_0 (xilinx.com:hls:forward_propagation:1.0) from (Rev. 2114921542) to (Rev. 2114921569)»· οι δύο
  revisions είναι οι `coreRevision` των IP του gan_base και του gan_D4. Block design αλλιώς ίδιο (`design_1.bd`: PL0 99.999985 MHz,
  HPM0 και HP0 128 bit, ίδια 5 blocks).
- Το «Generate Output Products» μετά το Upgrade ξεκίνησε τις out-of-context συνθέσεις στις 23:14:06 (του IP τελείωσε 23:26:16,
  0 CRITICAL WARNING/ERROR). Generate Bitstream 23:27: synth_1 τέλος 23:29:52, `design_1_wrapper.bit` 23:47:28. Μέγιστη μνήμη
  του impl_1 3832 MB.
- Το `runme.log` των synth_1/impl_1 κρατά στην αρχή το κείμενο των runs του gan_base_hw, που αντιγράφηκαν με το Save As· τα νέα
  runs γράφονται από κάτω. Οι μετρήσεις CRITICAL WARNING/ERROR εδώ είναι από την τελευταία «Start of session» και μετά.

## Αποτελέσματα (`design_1_wrapper_timing_summary_routed.rpt`, `design_1_wrapper_utilization_placed.rpt`)
- `clk_pl_0` 10.000 ns. **WNS 2.050 ns**, TNS 0.000, WHS 0.009 ns, THS 0.000, «All user specified timing constraints are met.»
- 0 CRITICAL WARNING και 0 ERROR σε όλα τα runs.
- Placed: CLB LUTs 12858 (18.22%), CLB Registers 6374 (4.52%), Block RAM Tile 3 (1.39%), **DSPs 190 (52.78%)**. Η εκτίμηση της
  C synthesis ήταν 130 DSP (R05: 100 στο layer_3, 30 στο layer_2, 0 στους 60 πολλαπλασιασμούς του layer_1, που η HLS έβαλε σε LUT)·
  το Vivado έβαλε σε DSP και τους πολλαπλασιασμούς του layer_1. Επαλήθευση (18/12): `report_utilization -hierarchical` στο
  checkpoint της σύνθεσης του IP (`design_1_forward_propagation_0_0_synth_1/design_1_forward_propagation_0_0.dcp`, άνοιγμα μόνο για
  ανάγνωση) → `forward_propagation_utilization_hier_synth.rpt`: DSP Blocks `Pipeline_layer_1` 60, `Pipeline_layer_2` 30,
  `Pipeline_layer_3` 100, `read_input` 0, σύνολο 190.
- MD5 του `impl_1\design_1_wrapper.bit`: `46F3C2CB6A0FC154F06F51624DF10053`.

Συνεχίζεται με Export Hardware (`gan_opt.xsa`), platform, applications `-O2`/`-O3`, τα αρχεία για το Jupyter (`gan_b8.*`) και τα runs.

## Αρχεία για το Jupyter
- `C:\Labs\askhsh6_ws\jupyter\gan_b8.bit` (MD5 `46F3C2CB6A0FC154F06F51624DF10053`, = `impl_1\design_1_wrapper.bit`) και `gan_b8.hwh`
  (= `gan_opt_hw.gen\sources_1\bd\design_1\hw_handoff\design_1.hwh`, 23:13:56, μετά το Upgrade).
- `gan_opt.xsa` (23:57:41) → `gan_opt_platform` (Build 00:05, logs χωρίς error· το `gan_opt.bit` της πλατφόρμας έχει το ίδιο MD5)
  → `gan_opt_app` (`-O2`, build `-O2 -g3`) και `gan_opt_O3` (`-O3`, build `-O3 -g3`), με τα αρχεία του `designs\sw` και τον driver
  του gan_D4.
