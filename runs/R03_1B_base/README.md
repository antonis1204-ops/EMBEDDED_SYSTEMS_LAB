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

## Export Hardware, platform, application (Vitis)
- Export Hardware με bitstream: `C:\Labs\askhsh6_ws\vivado\gan_base_hw\gan_base.xsa` (23:12)· το `gan_base.bit` μέσα στο xsa έχει
  ίδιο MD5 με το `impl_1\design_1_wrapper.bit`.
- Platform `gan_base_platform` (standalone, psu_cortexa53_0, 64-bit, gcc, boot artifacts), Build 23:29–23:33· στα
  `standalone_psu_cortexa53_0_build.log` και `zynqmp_fsbl_build.log` καμία γραμμή error. Το `hw\sdt\gan_base.bit` της πλατφόρμας
  έχει το ίδιο MD5 (`5A7AFFCF…`).
- `xparameters_excerpt.txt`: `XPAR_FORWARD_PROPAGATION_0_BASEADDR 0xa0000000`, `XPAR_CPU_CORE_CLOCK_FREQ_HZ 1199999756`,
  `COUNTS_PER_SECOND` = `XSLEEPTIMER_FREQ` = `XPAR_CPU_TIMESTAMP_CLK_FREQ 33333328` (ίδια με την 5η). Άρα τα «ticks» του `main.cpp`
  είναι 33.33 MHz· οι κύκλοι του PL στα 100 MHz βγαίνουν από τα μs (μs × 100).
- Application `gan_base_app` στο `gan_base_platform`, «Copy sources to component»: `designs\sw\{main.cpp, dataset.h,
  sw_reference.h, software_weight_definitions.h}` (ίδια byte προς byte με το `Source_codes/sw/src`) και
  `gan_base\forward_propagation\hls\impl\ip\drivers\forward_propagation_v1_0\src\xforward_propagation_hw.h`. «Application –
  Platform Build Dependency»: «Only build application», Workspace Preference.
- `UserConfig.cmake`: `set(USER_COMPILE_OPTIMIZATION_LEVEL "-O2")`, `-g3`. Build 23:39 (`build.log`): «Compiler Flags: … -O2 -g3»,
  `gan_base_app.elf` text 1666936, data 134620, bss 3159028· ο driver μπήκε στη μεταγλώττιση (`.ninja_deps`).

## Run στην πλακέτα (`uart_O2.txt`, 17/12/2026, μετά το άνοιγμα του PuTTY στις 23:48:33, gan_base_platform / gan_base_app, -O2)
- BOOT = JTAG, USB στο PROG UART, PuTTY στη **COM8** (στην 5η ήταν COM7), 115200. Vitis → FLOW → gan_base_app → Run. Η έξοδος
  αντιγράφηκε από το παράθυρο του PuTTY (Copy All to Clipboard), γιατί το logging δεν είχε ενεργοποιηθεί.
- `Hardware time / image :    23732.0 ticks  (  711.96 us)` → **71196 κύκλοι** στα 100 MHz (μs × 100). Estimation της 1Α (R01):
  70995 κύκλοι = 709.95 μs· η πλακέτα +201 κύκλοι (+2.01 μs, +0.28%).
- `Software time / image :     8062.4 ticks  (  241.87 us)` (ARM, -O2). `Speed-Up : 0.340` (< 1: το HW χωρίς optimization είναι
  1/0.340 = 2.94 φορές πιο αργό από τον ARM). Έλεγχος: 23732.0 / 33333328 s = 711.96 μs, 8062.4 / 23732.0 = 0.340.
- Ποιότητα στις 1000 εικόνες (παραγόμενο μισό): max error 57, PSNR 38.17 dB· idx 10: 16 / 39.67 dB, idx 11: 17 / 39.56 dB,
  idx 12: 13 / 44.05 dB. Ίδια με την πρόβλεψη της F05 με μοντέλο C (ΣΗΜΕΙΩΣΕΙΣ §7).
- `PMU-FW is not running, certain applications may not be supported.`: μήνυμα του FSBL στην εκκίνηση μέσω JTAG, όπως στην 5η·
  το run ολοκληρώθηκε (`Done.`).
