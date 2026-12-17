# R01 — 1Α: gan_base (χωρίς βελτιστοποιήσεις)

- Ημερομηνία: 17/12/2026, Vitis Unified IDE 2026.2 (Build 6713330), Windows 10, workspace `C:\Labs\askhsh6_ws`. Ο φοιτητής στο GUI.
- Σχέδιο: `designs\base` = `Source_codes/hls/src` και `Source_codes/hls/tb` αυτούσια (R00). Design files `network.cpp`, `network.h`·
  testbench files `tb_network.cpp`, `sw_reference.h`, `software_weight_definitions.h` και
  `C:/Labs/EMBEDDED_SYSTEMS_LAB/Source_codes/data/data.txt`· top `forward_propagation`.
- Part `xczu3eg-sfvc784-2-e`, ρολόι 10 ns, uncertainty προεπιλογή (2.70 ns), `ip_catalog`, και οι 4 γραμμές της F01 σ.4 στο τέλος
  (`hls_config.cfg` εδώ· είναι και η βάση του `scripts/run_csynth.ps1`).

## C simulation (`forward_propagation_csim.log`, `hls_run_csim.log`)
```
BITS = 8, LUT size = 1024, images = 20
Max pixel error (0..255) : 50
MSE (0..255)             : 9.313
PSNR (generated pixels)  : 38.44 dB
TEST PASSED
INFO: [SIM 1] CSim done with 0 errors.
```
Ίδια με τον έλεγχο της F05 με g++ (ΣΗΜΕΙΩΣΕΙΣ §7). Διάρκεια 24 s. Μόνο warning: `'__GMP_LIBGMP_DLL' macro redefined` από το
`gmp.h` του Vitis. Το `data.txt` (tb.file) αντιγράφεται από το Vitis στο `forward_propagation\hls\csim\build\`, όπου τρέχει ο
testbench, άρα βρίσκεται χωρίς `csim.argv` (ανοιχτό σημείο ΣΗΜΕΙΩΣΕΙΣ §6).

## C synthesis (`forward_propagation_csynth.rpt`, `forward_propagation_csynth_full.rpt`, `hls_compile.log`)
Estimated clock 7.300 ns (target 10.00 ns, uncertainty 2.70 ns), `Estimated Fmax: 136.99 MHz`. Διάρκεια 1 min 15 s.

| Latency (κύκλοι) min | max | Απόλυτο min | max | Interval min | max | Pipeline |
|---|---|---|---|---|---|---|
| 70995 | 70995 | 0.710 ms | 0.710 ms | 70996 | 70996 | no |

Κανένα loop δεν είναι pipelined, οπότε όλα φαίνονται στο report της top (δεν υπάρχουν υπο-modules).

| Loop | Latency | Iteration latency | II | Trip count | Pipelined |
|---|---|---|---|---|---|
| read_input | 2352 | 6 | - | 392 | no |
| layer_1 | 24696 | 63 | - | 392 | no |
| + VITIS_LOOP_55_1 | 60 | 2 | - | 30 | no |
| layer_1_act | 60 | 2 | - | 30 | no |
| layer_2 | 3100 | 62 | - | 50 | no |
| + VITIS_LOOP_70_2 | 60 | 2 | - | 30 | no |
| layer_3 | 40768 | 104 | - | 392 | no |
| + VITIS_LOOP_80_3 | 100 | 2 | - | 50 | no |

Κάθε latency = trip count × iteration latency (π.χ. 392 × 104 = 40768). Άθροισμα των loops 70976, άρα 19 κύκλοι έξω από τα loops.
Το `layer_3` έχει τους περισσότερους κύκλους (40768, 57,4% του 70995), μετά το `layer_1` (24696, 34,8%).

| Πόροι | BRAM_18K | DSP | FF | LUT | URAM |
|---|---|---|---|---|---|
| Total | 30 | 2 | 2155 | 3409 | 0 |
| Available | 432 | 360 | 141120 | 70560 | 0 |
| % | 6 | ~0 | 1 | 4 | 0 |

- Memory: `W1` 6 BRAM (11760 × 9 bit), `W2` 2 (1500 × 10), `W3` 12 (19600 × 10), `tanh_vals` 1 (1024 × 9), `xbuf` 1 (392 × 10),
  `layer_1_out` και `layer_2_out` σε FF/LUT. Instance `gmem_m_axi` 8 BRAM.
- Πολλαπλασιαστές: `mul_16ns_10s_26` και `mul_17s_10s_27` με 1 DSP ο καθένας, `mul_9s_10s_19` σε LUT (62).
- Interface: `m_axi_gmem_RDATA`/`WDATA` 128 bit, `s_axi_control`.
- Warnings: `[SYNCHK 200-23] ../designs/base/src/network.cpp:50: variable-indexed range selection may cause suboptimal QoR.`
  (γραμμή `xbuf[i] = x[i];`, η μετατροπή float σε `ap_fixed`) και `[RTGEN 206-101] Design contains AXI ports. Reset is fixed to
  synchronous and active low.`
