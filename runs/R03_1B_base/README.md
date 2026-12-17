# R03 — 1Β: gan_base στο Vivado (bitstream 1)

- Ημερομηνία: 17/12/2026, Vivado 2026.2, ο φοιτητής στο GUI. Project `C:\Labs\askhsh6_ws\vivado\gan_base_hw` (board
  `realdigital.org:aup-zu3-4gb:part0:1.0`), IP repository `C:\Labs\askhsh6_ws\gan_base\forward_propagation\hls\impl` (R01).
- Block design (`design_1.bd`), όπως F01 της 5ης σ.4–6: MPSoC με Board Preset· M_AXI_HPM0_FPD και S_AXI_HP0_FPD των 128 bit
  (HPM1 FPD, HPM0 LPD ανενεργά)· PL0 = 100 MHz (`PSU__CRL_APB__PL0_REF_CTRL__ACT_FREQMHZ 99.999985`)· ACPU 1199.999756 MHz·
  `forward_propagation_0` με `C_M_AXI_GMEM_DATA_WIDTH` 128 (προεπιλογή του IP)· 2 SmartConnect, `rst_ps8_0_99M`· όλα στο
  `pl_clk0`· IP στο `0x00A0000000` (64K). HDL wrapper «Let Vivado manage».
- Generate Bitstream: εργασίες από 22:37:18 (`.jobs`), synth_1 τέλος 22:53:29, `design_1_wrapper.bit` 23:02:42 (περίπου 26 λεπτά,
  με τις συνθέσεις του Vitis να τρέχουν παράλληλα). Μέγιστη μνήμη του impl_1 3587 MB (`runme.log`).

## Αποτελέσματα (`design_1_wrapper_timing_summary_routed.rpt`, `design_1_wrapper_utilization_placed.rpt`)
- `clk_pl_0` 10.000 ns (100.000 MHz). **WNS 4.483 ns**, TNS 0.000, WHS 0.011 ns, THS 0.000, «All user specified timing
  constraints are met.»
- 0 CRITICAL WARNING και 0 ERROR στα `runme.log` όλων των runs (5 out-of-context, synth_1, impl_1).
- Placed: CLB LUTs 8318 (11.79%· LUT as Logic 7762, LUT as Memory 556), CLB Registers 4607 (3.26%), Block RAM Tile 2.5
  (1.16%), DSPs 3 (0.83%).
- MD5 του `impl_1\design_1_wrapper.bit`: `5A7AFFCFBC333B3D1225B4B70CB15F91`.

Συνεχίζεται με Export Hardware, platform, application `-O2` και το run στην πλακέτα.
