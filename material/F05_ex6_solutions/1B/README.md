# 1Β: Πρώτη εκτέλεση στην πλακέτα (baseline, host με -O2)

## Τι ζητά

> «Δοκιμάστε τώρα να παράξετε bitstream, να φτιάξετε το Platform component και να κάνετε compile το Application Component με -Ο2 optimization flags, προγραμματίζοντας το board μέσω JTAG. (Αγνοείστε πιθανά warnings κατά το compilation). Σε πόσους κύκλους τρέχει? Συμφωνεί με το estimation? Ποιο είναι το speed-up σε σχέση με την SW εκτέλεση στον ARM?»

## Ποια αρχεία χρησιμοποιούμε

Κώδικα δεν γράφουμε. Γι' αυτό ο φάκελος `1B` έχει μόνο αυτό το README.

| Τι | Από πού |
|---|---|
| Το IP του επιταχυντή | Το HLS component `gan_base` του 1Α (ίδιος κώδικας, ίδιο config). |
| Το πρόγραμμα του ARM | `given_code/sw/src/main.cpp`, `dataset.h`, `sw_reference.h`, `software_weight_definitions.h`, όλα **αυτούσια**. |
| Ο «χάρτης» των καταχωρητών του IP | `xforward_propagation_hw.h`. Τον παράγει το Vitis στο Package (βήμα Α). |
| Οδηγίες με φωτογραφίες | `given_docs/NewExercise5_HLS.pdf`, σελ. 4–9 (ίδια ροή με την 5η άσκηση). |

**Γιατί δεν αλλάζουμε το `main.cpp`:** κάνει ήδη όλα όσα ζητά το ερώτημα.

- Τρέχει τις 1000 εικόνες του `dataset.h` μία φορά στο HW (IP) και μία στο SW (ARM).
- Μετρά τον μέσο χρόνο ανά εικόνα και για τα δύο, και τυπώνει το speed-up.
- Συγκρίνει τις εξόδους HW και SW (max error, PSNR).
- Βρίσκει μόνο του τη διεύθυνση του IP (από το `xparameters.h` της πλατφόρμας) και τους καταχωρητές του (από το `xforward_propagation_hw.h`).

Το `main.cpp` το μεταγλωττίσαμε (με -O2) και το τρέξαμε σε υπολογιστή, βάζοντας στη θέση του IP το μοντέλο C του `network.cpp`. Δούλεψε κανονικά και έβγαλε τα νούμερα ποιότητας που γράφουμε παρακάτω.

## Ονόματα που προτείνουμε

```
C:\lab6_ws\
├── solutions\
├── gan_base\            HLS component (από το 1Α)
├── vivado_base\         Vivado project (βήμα Β)
├── gan_base.xsa         export του Vivado (βήμα Β12)
├── plat_base\           Platform component (βήμα Γ)
└── app_base\            Application component (βήμα Δ)
```

## Βήματα

### Α. Package του IP (Vitis)

1. Στο component `gan_base`: **Flow → PACKAGE → Run**. Δεν αλλάζουμε τίποτα στο παράθυρο που ανοίγει.
2. Μόλις τελειώσει, υπάρχουν:
   - το IP στον φάκελο `C:\lab6_ws\gan_base\forward_propagation\hls\impl\ip`·
   - ο driver στο `C:\lab6_ws\gan_base\forward_propagation\hls\impl\ip\drivers\forward_propagation_v1_0\src\xforward_propagation_hw.h`.

### Β. Block design και bitstream (Vivado 2026.2)

1. Ανοίγουμε το Vivado 2026.2. Αν η πλακέτα δεν εμφανίζεται στη λίστα, γράφουμε στο **Tcl Console**: `set_param board.repoPaths [list "<path>/board-files"]`.
2. **File → Project → New** → όνομα `vivado_base`, location `C:\lab6_ws` → **RTL Project** με ✔ *Do not specify sources now* → **Boards**: αναζήτηση `AUP-ZU3` → η έκδοση **4GB** → Finish.
3. **Tools → Settings → IP → Repository → «+»** → `C:\lab6_ws\gan_base\forward_propagation\hls\impl` → OK. Πρέπει να γράψει ότι βρέθηκε 1 IP.
4. **IP INTEGRATOR → Create Block Design** (όνομα `design_1`).
5. **«+»** → `Zynq UltraScale+ MPSoC`. Στην πράσινη μπάρα: **Run Block Automation** με ✔ *Apply Board Preset*.
6. Διπλό κλικ στο MPSoC:
   - **PS-PL Configuration → PS-PL Interfaces:**
     - Master Interface: ✔ μόνο το **AXI HPM0 FPD** (όχι HPM1 FPD, όχι HPM0 LPD).
     - Slave Interface → AXI HP: ✔ μόνο το **AXI HP0 FPD**.
   - **Clock Configuration → Output Clocks → Low Power Domain Clocks → PL Fabric Clocks:** **PL0** ✔ με Requested Freq **100** MHz (ίδιο με το clock της HLS).
   - OK. (Φωτογραφίες: `NewExercise5_HLS.pdf` σελ. 5.)
7. **«+»** → `forward_propagation`. Διπλό κλικ πάνω του → **Data width = 128**, όπως ζητά η 5η άσκηση → OK.
8. **Run Connection Automation** → ✔ *All Automation* → OK. Συνδέονται μόνα τους το `s_axi_control` με το HPM0, το `m_axi_gmem` με το HP0, τα ρολόγια, τα reset και το interrupt.
9. **Validate Design** (F6): δεν πρέπει να βγάλει errors.
10. **Sources → Design Sources →** δεξί κλικ στο `design_1` **→ Create HDL Wrapper** → *Let Vivado manage wrapper and auto-update* → OK.
11. **Program and Debug → Generate Bitstream** → OK σε ό,τι ρωτήσει. Θέλει ~20–30 λεπτά.
12. **File → Export → Export Hardware** → *Include bitstream* → όνομα `gan_base`, φάκελος `C:\lab6_ws` → Finish. Βγαίνει το `C:\lab6_ws\gan_base.xsa`.

### Γ. Platform component (Vitis)

1. **File → New Component → Platform** → όνομα `plat_base`.
2. Flow: **Hardware Design** → επιλέγουμε το `C:\lab6_ws\gan_base.xsa`.
3. OS and Processor: αφήνουμε την προεπιλογή (**standalone**, **psu_cortexa53_0**), όπως στη φωτογραφία της `NewExercise5_HLS.pdf` σελ. 7 → Finish.
4. **Build** στο `plat_base`.

### Δ. Application component (Vitis)

1. **File → New Component → Application** → όνομα `app_base` → Platform: `plat_base` → Domain: η προεπιλογή.
2. **Source files → Add files**:
   - `solutions/given_code/sw/src/main.cpp`
   - `solutions/given_code/sw/src/dataset.h`
   - `solutions/given_code/sw/src/sw_reference.h`
   - `solutions/given_code/sw/src/software_weight_definitions.h`
   - `C:\lab6_ws\gan_base\forward_propagation\hls\impl\ip\drivers\forward_propagation_v1_0\src\xforward_propagation_hw.h`
3. **app_base → Settings → UserConfig.cmake → Optimization → Optimization Level → `-O2`**.
4. **Build**. Τα warnings τα αγνοούμε, όπως λέει η εκφώνηση. Μόνη εξαίρεση είναι το warning `xforward_propagation_hw.h not found`: αν εμφανιστεί, δεν προσθέσαμε τον driver και πρέπει να ξανακάνουμε το βήμα 2.

### Ε. Εκτέλεση στην πλακέτα (JTAG + UART)

1. Ο διακόπτης **BOOT** της πλακέτας στη θέση **JTAG** (δεξιά· φωτογραφία: `NewExercise5_HLS.pdf` σελ. 8). Συνδέουμε το καλώδιο USB-C στη θύρα **«PROG UART»** της πλακέτας. Από αυτή περνούν και το JTAG και το UART. **Όχι** στη «USB 3.0 DRP I», που είναι για το Jupyter του Μέρους 2.
2. Ανοίγουμε τερματικό στη σειριακή θύρα με **115200** baud:
   - Windows: **PuTTY** → Serial → `COMx` (τον αριθμό τον βλέπουμε στη Διαχείριση Συσκευών). Καλό είναι να ενεργοποιήσουμε και *Session → Logging → All session output*, ώστε η έξοδος να σωθεί σε αρχείο.
   - Linux: `screen /dev/ttyACMx 115200`.
3. Στο Vitis: **app_base → Run**. Το Vitis προγραμματίζει το FPGA με το bitstream και τρέχει το πρόγραμμα.
4. Περιμένουμε το `Done.` στο τερματικό. Το εκτελέσιμο είναι μεγάλο, γιατί έχει μέσα το dataset (~1.5 MB) και τα βάρη. Γι' αυτό το φόρτωμα μέσω JTAG μπορεί να πάρει από μερικά έως δεκάδες δευτερόλεπτα πριν εμφανιστεί η πρώτη γραμμή· είναι φυσιολογικό. Μετά, η εκτέλεση κρατά λίγα δευτερόλεπτα: ~1–2 s το HW κομμάτι και κάτω από 0.5 s το SW.

## Πώς βγάζουμε τις τρεις απαντήσεις

1. **Σε πόσους κύκλους τρέχει;** Από τη γραμμή `Hardware time / image`:
   - **κύκλοι του PL = μs × 100**, επειδή το IP τρέχει στα 100 MHz, άρα 1 μs = 100 κύκλοι·
   - αν η γραμμή `Timer` γράφει ≈100 000 000 ticks/s (π.χ. 99 99x xxx), τα ticks είναι ήδη, πρακτικά, κύκλοι των 100 MHz.
2. **Συμφωνεί με το estimation;** Συγκρίνουμε με το Latency του report του 1Α: διαφορά % = (μετρημένοι − εκτίμηση) / εκτίμηση. Περιμένουμε **ίδια τάξη μεγέθους, με τη μέτρηση λίγο μεγαλύτερη** (μερικά % έως ~20%). Δύο λόγοι:
   - Η εκτίμηση της HLS υποθέτει μια **μικρή, σταθερή** καθυστέρηση για κάθε πρόσβαση στη μνήμη (λίγοι κύκλοι). Στο baseline όμως κάθε ένα από τα 392 `x[i]` διαβάζεται χωριστά, και κάθε ένα από τα 392 `y[i]` γράφεται χωριστά. Στην πλακέτα, κάθε τέτοια πρόσβαση περνά από το SmartConnect και το HP0 ως τη DDR και θέλει περισσότερους κύκλους από όσους υπέθεσε η HLS.
   - Ο χρόνος του `main.cpp` μετρά **ολόκληρη την κλήση**: flush/invalidate της cache, εγγραφή των διευθύνσεων και του `ap_start` μέσω AXI-Lite, και αναμονή του `ap_done` με polling. Τίποτα από αυτά δεν υπάρχει στο report της HLS.
3. **Speed-up;** Το τυπώνει το ίδιο το πρόγραμμα: `Speed-Up = χρόνος SW / χρόνος HW`. Περιμένουμε **< 1**, δηλαδή το baseline HW είναι πιο **αργό** από τον ARM. Ο λόγος:
   - ο Cortex-A53 τρέχει στο ~1.2–1.3 GHz, δηλαδή με ρολόι ~12 φορές πιο γρήγορο από το PL·
   - το baseline HW κάνει τους 32 860 πολλαπλασιασμούς-προσθέσεις ανά εικόνα έναν-έναν, με λίγους κύκλους τον καθένα, χωρίς κανέναν παραλληλισμό.
   
   Αυτό είναι ακριβώς το κίνητρο για το 1Γ. Το HLS δεν δίνει ταχύτητα «δωρεάν»: χρειάζονται pragmas.

## Τι κρατάμε για την αναφορά

1. Screenshot (ή το log του PuTTY) με **όλη** την έξοδο του UART.
2. Προαιρετικά, screenshot του block design του Vivado.
3. Πίνακας:

| | HLS εκτίμηση (1Α) | Πλακέτα |
|---|---|---|
| HW κύκλοι / εικόνα (100 MHz) | Latency = … | μs × 100 = … |
| HW χρόνος / εικόνα | Latency × 10 ns = … μs | … μs |
| SW χρόνος / εικόνα (ARM, -O2) | – | … μs |
| Speed-up (SW / HW) | – | … |
| Διαφορά μέτρησης–εκτίμησης | – | … % |

## Ιδέες για σχολιασμό (πρόχειρο)

Δεν είναι τελικό κείμενο. Είναι σημεία που αξίζει να ελέγξουμε στα νούμερα και να σχολιάσουμε.

- **Μέτρηση έναντι εκτίμησης.** Περιμένουμε τη μέτρηση λίγο μεγαλύτερη από το Latency του 1Α. Οι δύο λόγοι:
  - η HLS υποθέτει μικρή σταθερή καθυστέρηση ανά πρόσβαση στη μνήμη, ενώ στην πλακέτα κάθε `x[i]` και `y[i]` περιμένει χωριστά την πραγματική (μεγαλύτερη) καθυστέρηση της DDR·
  - ο χρόνος του `main.cpp` μετρά και το κόστος της κλήσης (flush/invalidate, AXI-Lite, polling).
- **Διαφορά μέτρησης–εκτίμησης.** `t_μετρημένο − Latency / 100 MHz`. Περιέχει **και** την επιπλέον αναμονή της DDR **και** το κόστος της κλήσης (flush/invalidate, AXI-Lite, polling). Αξίζει να τη γράψουμε σε μs και σε %. Στο 1Γ, όπου ο υπολογισμός θα γίνει πολύ γρηγορότερος, το κόστος της κλήσης θα είναι μεγαλύτερο μέρος του συνολικού χρόνου.
- **Speed-up < 1 και γιατί.**
  - Ο ARM έχει ρολόι ~12 φορές γρηγορότερο από το PL.
  - Το baseline HW δεν έχει κανέναν παραλληλισμό.
  - Η HLS δεν δίνει ταχύτητα «δωρεάν»: χρειάζονται pragmas. Στο γράφημα του LL5 slide 38 το «Initial Design» είναι **κάτω** από τη CPU, ακριβώς όπως το δικό μας baseline.
- **Κύκλοι ανά MAC, HW και SW.** Σύγκριση με ίδια μονάδα:
  - HW: κύκλοι PL / 32 860·
  - SW: (μs × συχνότητα ARM) / 32 860.
  
  Δείχνει ότι και οι δύο κάνουν περίπου «μία πράξη κάθε λίγους κύκλους». Η διαφορά βγαίνει σχεδόν όλη από τη συχνότητα.
- **Η ποιότητα ως έλεγχος ορθότητας.** Max error 57 και PSNR 38.17 dB, ίδια με όσα δίνει το μοντέλο C στις ίδιες 1000 εικόνες. (Η C-sim του 1Α δίνει 50 / 38.44 dB επειδή ελέγχει μόνο 20 εικόνες.) Άρα το υλικό κάνει ακριβώς ό,τι ο κώδικας C.

## Τι περιμένουμε να δούμε στο UART

```
=== GAN generator: HLS IP vs Cortex-A53 (standalone) ===
IP base address : 0xa0000000
Images          : 1000
Timer           : ≈100000000 ticks/s
Starting hardware calculations...
Hardware calculations finished.
Starting software calculations...
Software calculations finished.

Hardware time / image :   ...  ticks  (  ~700–1700 us)
Software time / image :   ...  ticks  (   ~110–230 us)
Speed-Up              :   ~0.1–0.3  (< 1)

Quality over all 1000 images (generated half):
  Max pixel error : 57
  PSNR            : 38.17 dB
  idx 10 : max error  16, PSNR  39.67 dB
  idx 11 : max error  17, PSNR  39.56 dB
  idx 12 : max error  13, PSNR  44.05 dB

Done.
```

- Οι **χρόνοι** είναι εκτιμήσεις μας: η HLS θα δώσει την ακριβή εκτίμηση στο 1Α, και η πλακέτα το πραγματικό νούμερο.
- Τα **νούμερα ποιότητας** τα υπολογίσαμε ακριβώς, γιατί το IP κάνει bit-προς-bit ό,τι και ο κώδικας C. Μπορεί να διαφέρουν μόνο στο δεύτερο δεκαδικό του PSNR, επειδή ο ARM στρογγυλεύει τις πράξεις float της αναφοράς λίγο διαφορετικά από τον υπολογιστή μας.
- Τα ίδια νούμερα ποιότητας θα βγουν και στο 1Γ. Τα pragmas αλλάζουν την ταχύτητα, όχι το αποτέλεσμα, οπότε αυτό είναι ένας δωρεάν έλεγχος ορθότητας.

## Παγίδες

- **PL0 ≠ 100 MHz:** το IP σχεδιάστηκε για 10 ns. Με άλλο ρολόι οι κύκλοι δεν αντιστοιχούν στα μs × 100.
- **`ERROR: timeout waiting for ap_done`:** δεν φορτώθηκε το bitstream, ή η διεύθυνση του IP είναι λάθος, ή λείπει η σύνδεση `m_axi_gmem` → HP0. Ελέγχουμε το block design και το Address Editor (το IP πρέπει να είναι στο `0xA000_0000`).
- **Δεν βγαίνει τίποτα στο τερματικό:** λάθος θύρα COM ή baud rate (πρέπει 115200), ή ο διακόπτης BOOT δεν είναι σε JTAG.
- Κρατάμε το Vivado project και την πλατφόρμα. Στο 1Γ θα επαναλάβουμε την ίδια ροή για την optimized σχεδίαση.
