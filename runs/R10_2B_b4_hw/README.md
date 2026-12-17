# R10 — 2Β: gan_b4_hw (bitstream 3, 4 bit) σε batch mode

- Ημερομηνία: 17–18/12/2026, 23:47:59–00:18:36, Vivado 2026.2 batch mode, τοπική συνεδρία (Α10), με
  `scripts/make_bitstream.tcl` (δοκιμασμένο πρώτα σε αντίγραφο ενός project της 5ης, χωρίς bitstream):
  ```
  vivado -mode batch -nojournal -log gan_b4_hw_batch.log -source scripts/make_bitstream.tcl -tclargs
    C:/Labs/askhsh6_ws/vivado/gan_base_hw/gan_base_hw.xpr gan_b4_hw C:/Labs/askhsh6_ws/vivado/gan_b4_hw
    C:/Labs/askhsh6_ws/cli/b4/forward_propagation/hls/impl 1
  ```
  Ό,τι και στο GUI (Α6): το `gan_base_hw` ανοίγει μόνο για ανάγνωση (το `.xpr` και το bitstream του δεν άλλαξαν), `save_project_as
  -exclude_run_results` σε `gan_b4_hw`, IP repository → το IP του b4 (R04), `upgrade_ip` του HLS IP, `validate_bd_design`,
  `save_bd_design`, `launch_runs impl_1 -to_step write_bitstream -jobs 2`, `wait_on_runs impl_1`.
- `ip_upgrade.log`: «SUCCESS in the upgrade of design_1_forward_propagation_0_0 (xilinx.com:hls:forward_propagation:1.0) from (Rev.
  2114921542) to (Rev. 2114921550)» (2114921550 = `coreRevision` του IP του b4). `ip_status_before.txt`, `ip_status_after.txt`.
- Χρόνοι: out-of-context συνθέσεις από 23:49:14, synth_1 τέλος 00:07:32, `design_1_wrapper.bit` 00:18:32
  (`vivado_batch_stdout.txt`: `RESULT impl_1: write_bitstream Complete! 100%`).

## Αποτελέσματα (`design_1_wrapper_timing_summary_routed.rpt`, `design_1_wrapper_utilization_placed.rpt`)
- `clk_pl_0` 10.000 ns. **WNS 3.783 ns**, TNS 0.000, WHS 0.014 ns, «All user specified timing constraints are met.»
- 0 CRITICAL WARNING και 0 ERROR σε όλα τα runs και στην έξοδο του batch.
- Placed: CLB LUTs 15288 (21.67%), CLB Registers 7088 (5.02%), Block RAM Tile 25 (11.57%), DSPs 44 (12.22%). Η C synthesis του
  b4 έδινε 123 DSP (R04).
- Για το Jupyter: `C:\Labs\askhsh6_ws\jupyter\gan_b4.bit` (MD5 `D7CE524F784CA82FD766DAC187941C9B`, = `impl_1\design_1_wrapper.bit`)
  και `gan_b4.hwh` (= `gan_b4_hw.gen\sources_1\bd\design_1\hw_handoff\design_1.hwh`).
