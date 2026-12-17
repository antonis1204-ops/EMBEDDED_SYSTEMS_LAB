# R12 — 2Β: gan_b10_hw (bitstream 4, 10 bit) σε batch mode

- Ημερομηνία: 18/12/2026, 00:18:36–00:59:35, Vivado 2026.2 batch mode, τοπική συνεδρία (Α10), με `scripts/make_bitstream.tcl`,
  αμέσως μετά το bitstream 3 (R10):
  ```
  vivado -mode batch -nojournal -log gan_b10_hw_batch.log -source scripts/make_bitstream.tcl -tclargs
    C:/Labs/askhsh6_ws/vivado/gan_base_hw/gan_base_hw.xpr gan_b10_hw C:/Labs/askhsh6_ws/vivado/gan_b10_hw
    C:/Labs/askhsh6_ws/cli/b10/forward_propagation/hls/impl 1
  ```
- `ip_upgrade.log`: «SUCCESS in the upgrade of design_1_forward_propagation_0_0 (xilinx.com:hls:forward_propagation:1.0) from (Rev.
  2114921542) to (Rev. 2114921554)» (2114921554 = `coreRevision` του IP του b10, R04).
- Χρόνοι: οι out-of-context συνθέσεις κράτησαν ως τις 00:40 (περισσότερο από τα άλλα, παράλληλα με τα builds του Vitis), synth_1
  τέλος 00:43:24, `design_1_wrapper.bit` 00:59:12 (`vivado_batch_stdout.txt`: `RESULT impl_1: write_bitstream Complete! 100%`).

## Αποτελέσματα (`design_1_wrapper_timing_summary_routed.rpt`, `design_1_wrapper_utilization_placed.rpt`)
- `clk_pl_0` 10.000 ns. **WNS 2.461 ns**, TNS 0.000, WHS 0.011 ns, «All user specified timing constraints are met.»
- 0 CRITICAL WARNING και 0 ERROR σε όλα τα runs και στην έξοδο του batch.
- Placed: CLB LUTs 14776 (20.94%), CLB Registers 6946 (4.92%), Block RAM Tile 4 (1.85%), DSPs 190 (52.78%). Η C synthesis του
  b10 έδινε 190 DSP (R04).
- Για το Jupyter: `C:\Labs\askhsh6_ws\jupyter\gan_b10.bit` (MD5 `F50D0F73AB98AE10F5ABA707B9FA2F63`, = `impl_1\design_1_wrapper.bit`)
  και `gan_b10.hwh` (= `gan_b10_hw.gen\sources_1\bd\design_1\hw_handoff\design_1.hwh`).

## Σύνοψη των τεσσάρων bitstreams (placed)

| Bitstream | Σχέδιο | WNS | LUT | FF | BRAM tile | DSP | Run |
|---|---|---|---|---|---|---|---|
| 1 | base, 8 bit (R03) | 4.483 ns | 8318 | 4607 | 2.5 | 3 | R03 |
| 2 | D4, 8 bit (R09) | 2.050 ns | 12858 | 6374 | 3 | 190 | R09 |
| 3 | D4, 4 bit (R10) | 3.783 ns | 15288 | 7088 | 25 | 44 | R10 |
| 4 | D4, 10 bit (R12) | 2.461 ns | 14776 | 6946 | 4 | 190 | R12 |
