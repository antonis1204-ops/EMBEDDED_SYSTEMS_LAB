# 1Α: Baseline στο Vitis HLS (χωρίς βελτιστοποιήσεις)

## Τι ζητά

> «Δοκιμάστε να την θέσετε ως HW function με 100MHz ρολόι και κάντε estimate performance χωρίς να κάνετε κάποιο optimization. Καταγράψτε το report που δείχνει τα estimated resources και cycles της hardware function.» Επιπλέον, μπαίνουν 4 γραμμές στο τέλος του `hls_config.cfg`.

## Ποια αρχεία χρησιμοποιούμε

Όλα **αυτούσια** από τον φάκελο `solutions/given_code/` (ο κώδικας των καθηγητών, ανέγγιχτος):

| Ρόλος στο Vitis | Αρχείο |
|---|---|
| Design files | `given_code/hls/src/network.cpp`, `given_code/hls/src/network.h` |
| Testbench files | `given_code/hls/tb/tb_network.cpp`, `given_code/hls/tb/sw_reference.h`, `given_code/hls/tb/software_weight_definitions.h`, `given_code/data/data.txt` |
| Βρίσκονται μόνα τους μέσω `#include` (δεν τα προσθέτουμε) | `given_code/hls/src/weight_definitions.h`, `given_code/hls/src/tanh_lut.h`, `given_code/hls/src/tanh/tanh_8.h` |

**Τι αλλάζουμε εμείς:** μόνο 4 γραμμές στο `hls_config.cfg` (βήμα 7). Γι' αυτό ο φάκελος `1A` έχει μόνο αυτό το README. Κώδικα δεν αλλάζουμε, γιατί:

- το `network.cpp` έχει μόνο τα INTERFACE pragmas, δηλαδή είναι ήδη το baseline·
- το `network.h` έχει `GAN_BITS 8`.

Αυτό είναι το νόημα του baseline: μετράμε τον κώδικα «γυμνό», για να φανεί αργότερα (1Γ) τι κέρδος δίνουν τα δικά μας pragmas.

## Οργάνωση στον υπολογιστή

```
C:\lab6_ws\                 ← workspace του Vitis (χωρίς κενά και ελληνικά στο path)
├── solutions\              ← ολόκληρος ο φάκελος solutions, όπως είναι
│   ├── given_code\
│   └── 1A\
└── gan_base\               ← το HLS component· το φτιάχνει μόνο του το Vitis στο βήμα 1
    └── hls_config.cfg
```

## Βήματα

Φωτογραφίες των παραθύρων: `given_docs/NewExercise5_HLS.pdf` σελ. 2–3 (ίδια ροή με την 5η άσκηση).

0. Ανοίγουμε το **Vitis Unified IDE** → **Set Workspace** → `C:\lab6_ws`.
1. **File → New Component → HLS**. Component name: `gan_base`. Component location: αφήνουμε την προεπιλογή (το workspace).
2. **Configuration File:** **Empty File** (όνομα `hls_config.cfg`).
3. **Source Files:**
   - Design files → *Add files* → `solutions/given_code/hls/src/network.cpp` και `network.h`.
   - Top function → *Browse* → `forward_propagation`.
   - Testbench files → *Add files* → `solutions/given_code/hls/tb/tb_network.cpp`, `sw_reference.h`, `software_weight_definitions.h` **και** `solutions/given_code/data/data.txt`.
4. **Select Part:** `xczu3eg-sfvc784-2-e`.
5. **Settings:** clock `10ns` (100 MHz). Flow target: Vivado IP. `package.output.format` = `ip_catalog`.
6. **Finish**.
7. Στο component: **Settings → hls_config.cfg → εικονίδιο «</>»** (προβολή κειμένου). Στο τέλος, μέσα στο `[hls]`, προσθέτουμε:
   ```
   syn.compile.pipeline_loops=0
   syn.array_partition.throughput_driven=off
   syn.interface.m_axi_max_widen_bitwidth=128
   syn.interface.m_axi_alignment_byte_size=16
   ```
   και αποθηκεύουμε (Ctrl+S).
8. **Flow → C SIMULATION → Run.** Η μεταγλώττιση κρατά ~0.5–1 λεπτό, γιατί τα headers με τα βάρη είναι μεγάλα· είναι φυσιολογικό. Ελέγχουμε την έξοδο (δες «Τι περιμένουμε» παρακάτω).
9. **Flow → C SYNTHESIS → Run.** Μετά **Reports → Synthesis**.

Μετά το βήμα 7, το `gan_base/hls_config.cfg` πρέπει να μοιάζει έτσι (τις γραμμές `syn.file`/`tb.file` τις γράφει μόνο του το Vitis, οπότε μπορεί να διαφέρουν λίγο):

```
part=xczu3eg-sfvc784-2-e

[hls]
flow_target=vivado
package.output.format=ip_catalog
clock=10ns
syn.top=forward_propagation
syn.file=../solutions/given_code/hls/src/network.cpp
syn.file=../solutions/given_code/hls/src/network.h
tb.file=../solutions/given_code/hls/tb/tb_network.cpp
tb.file=../solutions/given_code/hls/tb/sw_reference.h
tb.file=../solutions/given_code/hls/tb/software_weight_definitions.h
tb.file=../solutions/given_code/data/data.txt

syn.compile.pipeline_loops=0
syn.array_partition.throughput_driven=off
syn.interface.m_axi_max_widen_bitwidth=128
syn.interface.m_axi_alignment_byte_size=16
```

Αν η C-sim γράψει ότι δεν βρίσκει το `data.txt`, προσθέτουμε στο config μια γραμμή με το πλήρες path, π.χ. `csim.argv=C:/lab6_ws/solutions/given_code/data/data.txt`. Το testbench παίρνει το path από το πρώτο όρισμα (`argv[1]`).

## Τι κάνουν οι 4 γραμμές

| Γραμμή | Τι κάνει |
|---|---|
| `syn.compile.pipeline_loops=0` | Κλείνει το αυτόματο pipelining. Χωρίς αυτήν (προεπιλογή 64), το Vitis κάνει μόνο του pipeline κάθε loop με λιγότερες από 64 επαναλήψεις: εδώ τα τρία εσωτερικά loops (30, 30 και 50 επαναλήψεις) και το `layer_1_act` (30). |
| `syn.array_partition.throughput_driven=off` | Κλείνει το αυτόματο σπάσιμο πινάκων σε πολλές μνήμες (ARRAY_PARTITION). |
| `syn.interface.m_axi_max_widen_bitwidth=128` | Επιτρέπει «φαρδιές» προσβάσεις στη DDR: 128 bit, δηλαδή 4 float μαζί. |
| `syn.interface.m_axi_alignment_byte_size=16` | Λέει στο Vitis ότι τα δεδομένα στη DDR ξεκινούν σε διευθύνσεις πολλαπλάσιες των 16 bytes, ώστε να επιτρέπεται το παραπάνω. |

Οι δύο πρώτες κρατούν το baseline πραγματικά «χωρίς optimization». Οι δύο τελευταίες απλώς επιτρέπουν στο interface να γίνει γρήγορο όταν αργότερα του το ζητήσουμε.

## Τι κρατάμε για την αναφορά

1. Screenshot της C-sim με το `TEST PASSED`.
2. Screenshot του **Performance & Resource Estimates** (latency, interval, γραμμές ανά loop) και του πίνακα πόρων.
3. Ένας μικρός πίνακας:

| | Τιμή |
|---|---|
| Latency (κύκλοι) | … |
| Latency (μs, στα 100 MHz) | … |
| Interval (κύκλοι) | … |
| BRAM_18K / DSP / FF / LUT | … / … / … / … (και % της συσκευής) |
| Εκτιμώμενη περίοδος ρολογιού | … ns (στόχος 10 ns) |

## Ιδέες για σχολιασμό (πρόχειρο)

Δεν είναι τελικό κείμενο. Είναι σημεία που αξίζει να ελέγξουμε στα νούμερα και να σχολιάσουμε.

- **Ένα MAC τη φορά.** Κανένα loop δεν είναι pipelined, οπότε η latency κάθε loop ≈ trip count × iteration latency (LE6 slide 103). Το ελέγχουμε σε ένα παράδειγμα, π.χ. στο εσωτερικό loop του `layer_3` (50 επαναλήψεις).
- **Πού πάει ο χρόνος.** Συγκρίνουμε τα ποσοστά του report με το πλήθος των πράξεων κάθε layer:
  - `layer_3`: 19 600 MAC (~60%)·
  - `layer_1`: 11 760 (~36%)·
  - `layer_2`: 1 500 (~5%).
- **Interval = Latency + 1.** Η συνάρτηση δεν δέχεται νέα είσοδο πριν τελειώσει η προηγούμενη.
- **Λίγοι πόροι, γιατί τα loops μένουν «τυλιγμένα».** Η HLS φτιάχνει ένα σετ υλικού ανά loop και το ξαναχρησιμοποιεί (LL5 slide 36): ελάχιστα DSP, λίγα LUT/FF.
- **Οι BRAM είναι σχεδόν μόνο τα βάρη.**
  - 32 860 βάρη × 10 bit ≈ 329 Kbit, δηλαδή τουλάχιστον ~18 BRAM_18K αν «χωρούσαν» τέλεια.
  - Το report θα δείξει περισσότερες, γιατί οι BRAM έχουν σταθερά σχήματα (π.χ. 1K × 18 bit) και σε κάθε θέση των 18 bit χωράει ένα βάρος των 10 bit.
- **Τι θα γινόταν χωρίς τις 4 γραμμές.** Μία πρόταση αρκεί: το Vitis θα έκανε μόνο του pipeline τα loops με < 64 επαναλήψεις, και το «baseline» δεν θα ήταν baseline.
- **Βάση σύγκρισης.** Το νούμερο του 1Α είναι το σημείο αναφοράς για το 1Β (εκτίμηση έναντι πλακέτας) και για το 1Γ (πόσο κερδίζουν τα pragmas).

## Τι περιμένουμε να δούμε

**C-sim.** Τρέξαμε ήδη αυτά ακριβώς τα αρχεία με τα ίδια headers `ap_fixed` και πήραμε:

```
BITS = 8, LUT size = 1024, images = 20
Max pixel error (0..255) : 50
MSE (0..255)             : 9.313
PSNR (generated pixels)  : 38.44 dB
TEST PASSED
```

**C-synth:**
- Latency **της τάξης των 100 000 κύκλων**, δηλαδή κάπου από ~70 έως ~165 χιλιάδες (~0.7–1.7 ms). Οι 32 860 πολλαπλασιασμοί-προσθέσεις του δικτύου γίνονται ένας-ένας, με 2–5 κύκλους ο καθένας· το ακριβές νούμερο εξαρτάται από το πώς θα τους χρονοπρογραμματίσει η HLS. Οποιοδήποτε νούμερο σε αυτό το εύρος είναι λογικό.
- Σχεδόν όλος ο χρόνος πάει στα loops `layer_3` (19 600 πράξεις) και `layer_1` (11 760).
- Σε κάθε loop θα ισχύει περίπου: latency ≈ trip count × iteration latency, αφού τίποτα δεν επικαλύπτεται.
- Πόροι **λίγοι**:
  - ελάχιστα DSP (0–3, το πολύ ένας πολλαπλασιαστής ανά layer)·
  - ~25–45 BRAM_18K, κυρίως για τα βάρη (~6–10% της συσκευής). Το ακριβές νούμερο εξαρτάται από το πώς θα «στοιβάξει» η HLS τα βάρη των 10 bit στις BRAM·
  - λίγα % LUT/FF.
- Στη στήλη «Pipelined» όλα τα loops πρέπει να γράφουν **no**. Αν κάποιο γράφει yes, οι 4 γραμμές δεν «πέρασαν».
- **Interval = Latency + 1**: η συνάρτηση δεν είναι pipelined, οπότε νέα κλήση ξεκινά μόνο αφού τελειώσει η προηγούμενη (LE6 slide 103).

**Πώς διαβάζουμε τον πίνακα ανά loop:** τα εξωτερικά loops φαίνονται με τα ονόματά τους (`read_input`, `layer_1`, `layer_1_act`, `layer_2`, `layer_3`). Τα εσωτερικά δεν έχουν όνομα στον κώδικα, οπότε η HLS τα ονομάζει `VITIS_LOOP_<γραμμή>_<αριθμός>` και τα δείχνει από κάτω, μέσα στο loop που τα περιέχει.

## Παγίδες

- Αν ξεχάσουμε τις 4 γραμμές, το Vitis βελτιστοποιεί μόνο του και τα νούμερα **δεν** είναι baseline.
- **Δεν** προσθέτουμε κανένα pragma εδώ, και το `GAN_BITS` μένει 8.
- **Δεν** αλλάζουμε τίποτα μέσα στο `given_code`: το χρησιμοποιούν όλα τα ερωτήματα.
- Το component `gan_base` το κρατάμε: από αυτό θα βγει το IP και το bitstream του 1Β.
