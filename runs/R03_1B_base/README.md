# R03 — 1Β: base στην πλακέτα (JTAG), host -O0

- Ημερομηνία: 11/12/2026, Vivado/Vitis 2026.2, AUP-ZU3 4GB, BOOT = JTAG, UART στη COM7 (PuTTY 115200).
- HLS IP: knn_base (R01), PACKAGE χωρίς αλλαγές. Vivado project `knn_base_hw` όπως F01 σ.4–6: MPSoC με Board Preset, M_AXI_HPM0_FPD
  και S_AXI_HP0_FPD (128 bit), PL0 = 100 MHz (actual 99.999985), calcDistancesHW Data width 128, Connection Automation
  (`design_1.bd`). Από το preset: ACPU (A53) 1199.999756 MHz.
- Bitstream (`design_1_wrapper_timing_summary_routed.rpt`): **WNS 5.311 ns**, TNS 0, WHS 0.014 ns, «All user specified timing
  constraints are met». Χωρίς ERROR/CRITICAL WARNING. Placed: 3587 LUT (5.08%), 5299 FF (3.75%), 32 BRAM tiles (14.81%), 5 DSP.
- Export Hardware με bitstream → `knn_base.xsa` → platform `knn_base_platform` (standalone, psu_cortexa53_0, 64-bit, boot
  artifacts). BSP χτίστηκε· driver `XPAR_XCALCDISTANCESHW_0_BASEADDR = 0xa0000000`.
- Application `knn_base_app` με `Source_codes/host` (main.cpp, dataset.h, calcDist.h) αυτούσια, `-O0` (`UserConfig.cmake`, η
  προεπιλογή), `-g3`. Build χωρίς warnings (`build.log`).

## Έξοδος UART (`uart_O0.txt`, αυτούσια)
```
SW total: 1415069.0 us  (1381.90 us per call)
HW total: 5622235.0 us  (5490.46 us per call)
Speedup : 0.25x
Correct = 1024, Score = 1.000000
```
Οι 10 προτάσεις ίδιες με την F01 σ.9 και με την C simulation.

## Κύκλοι (στα 100 MHz, 1 μs = 100 κύκλοι)
- HW: 5490.46 μs ανά κλήση = **549046 κύκλοι**. Estimation της 1Α: 539730–572498 → μέσα στο εύρος (1.7% πάνω από το min,
  4.1% κάτω από το max).
- Ο χρόνος HW του `main.cpp` περιλαμβάνει και το flush της cache για την είσοδο (128 KB) και την έξοδο, το invalidate της
  εξόδου, την εκκίνηση και την αναμονή (polling) του accelerator.
- SW (ARM, -O0): 1381.90 μs ανά κλήση (αντιστοιχεί σε 138190 κύκλους των 100 MHz). Η F01 σ.9 δείχνει 1382.35 μs στο ίδιο
  σημείο.
- **Speedup 0.25x**: το μη βελτιστοποιημένο HW είναι περίπου 4 φορές πιο αργό από τον ARM.

## Σημείωση
`PMU-FW is not running, certain applications may not be supported.`: μήνυμα του FSBL στην εκκίνηση μέσω JTAG. Η εφαρμογή
έτρεξε σωστά (Correct = 1024).
