# R10 — 3: ο host με -O1, -O2, -O3 (χωρίς νέο bitstream, knn_fx_platform)

- Ημερομηνία: 12/12/2026. Applications στο knn_fx_platform με τα αρχεία του `designs\host`· αλλάζει μόνο το
  `USER_COMPILE_OPTIMIZATION_LEVEL` στο UserConfig.cmake. Το -O0 είναι το run του R07 (`../R07_2_fx/uart_O0.txt`).
- Ρολόι ARM: `XPAR_CPU_CORE_CLOCK_FREQ_HZ 1199999756` (1.2 GHz). Κύκλοι ARM ανά εσωτερική επανάληψη = µs × 1200 / 32768.
- Assembly: `aarch64-linux-gnu-objdump` του Vitis (`C:\Xilinx\2026.2\gnu\aarch64\nt\aarch64-linux\bin`), από το .elf κάθε build.

| Επίπεδο | SW µs/κλήση | HW µs/κλήση | Speedup | κύκλοι ARM / επανάληψη |
|---|---|---|---|---|
| -O0 | 1382.36 | 107.19 | 12.90x | 50.6 |
| -O1 | 407.63 | 107.01 | 3.81x | 14.9 |

- **-O0** (`asm_O0.txt`, συνάρτηση `calcDistances`, 57 εντολές): ο εσωτερικός βρόχος έχει 27 εντολές, από τις οποίες 14
  διαβάζουν ή γράφουν τη στοίβα (`ldr/str [sp, ...]`: i, j, sum, diff, δείκτες) και 3 είναι πράξεις float (fsub, fmul, fadd).
  Η ρίζα είναι κλήση βιβλιοθήκης (`bl sqrtf`).
- **-O1** (`asm_O1_main.txt`): η `calcDistances` γίνεται inline στη `main`. Ο εσωτερικός βρόχος έχει 8 εντολές (ldr, ldr, fsub,
  fmul, fadd, add, cmp, b.ne), όλα σε καταχωρητές. Η ρίζα γίνεται με την εντολή `fsqrt` (η `sqrtf` καλείται μόνο αν sum < 0).
  Οι 32 προσθέσεις μένουν μία μετά την άλλη (`fadd s0, s0, s31`).
