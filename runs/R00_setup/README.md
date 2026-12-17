# R00 — Βήμα 0 του ΟΔΗΓΟΥ: έλεγχος του υπολογιστή και φάκελοι των σχεδίων

- Ημερομηνία: 17/12/2026, τοπική συνεδρία, Windows 10 Home 10.0.19045. Repository στο `C:\Labs\EMBEDDED_SYSTEMS_LAB`, branch
  `ASKHSH6`, HEAD 9a493e7.

## Εργαλεία
- `vivado -version`: `vivado v2026.2 (64-bit)`, `SW Build 6713330 on Sat Nov 07 01:26:36 MST 2026`, `IP Build 6713107`,
  `Tool Version Limit: 2026.11`.
- `v++ --version`: `v++ v2026.2 (64-bit)`, `SW Build 6713330 on 2026-11-07-08:30:07`. Υπάρχουν τα `v++.bat`, `vitis-run.bat`,
  `vitis.bat` στο `C:\Xilinx\2026.2\Vitis\bin` και το `vivado.bat` στο `C:\Xilinx\2026.2\Vivado\bin` (ίδια με την 5η).
- Άδεια: στο `runme.log` του `knn_opt_hw` της 5ης (12/12) `A valid Vivado Design Suite BASIC license has been detected. Your current
  license is active and will expire on 11-dec-2027.` και `Got license for feature 'Vivado_Implementation' and/or device 'xczu3eg'`.

## Board files του AUP-ZU3
- Στο `C:\Labs\aup-zu3-bsp-master\board-files`. Το GUI του Vivado έχει τη διαδρομή στις προτιμήσεις του
  (`%APPDATA%\Xilinx\Vivado\2026.2\newvivado.xml`: `<repo_paths>C:/Labs/aup-zu3-bsp-master/board-files</repo_paths>`). Το project
  της 5ης την κρατά σχετικά: `BoardPartRepoPaths = $PPRDIR/../../../aup-zu3-bsp-master/board-files`, `BoardPart =
  realdigital.org:aup-zu3-4gb:part0:1.0`.
- Δοκιμή σε batch mode (`vivado -mode batch`, 25 s): πριν από το `set_param board.repoPaths` η `get_board_parts *aup-zu3*` δεν
  βρίσκει τίποτα· μετά δίνει `realdigital.org:aup-zu3-4gb:part0:1.0 realdigital.org:aup-zu3-8gb:part0:1.0`. Η `get_parts
  xczu3eg-sfvc784-2-e` βρίσκει το part. Άρα τα Tcl του batch ξεκινούν με
  `set_param board.repoPaths [list "C:/Labs/aup-zu3-bsp-master/board-files"]` (όπως λέει και το F04 της 5ης σ.4 για νέο session).

## Υπολογιστής
- CPU Intel Core i7-7567U, 2 πυρήνες, 4 νήματα.
- RAM 15,9 GB, ελεύθερη 6,9 GB τη στιγμή του ελέγχου (πριν ανοίξουν Vitis και Vivado).
- Δίσκος C: 53,4 GB ελεύθερα από 187,2 GB.
- Τα bitstreams της 5ης σε αυτόν τον υπολογιστή (`runme.log`, μέγιστη τιμή `peak` του log): synth_1 3114–3119 MB, impl_1
  3551–3632 MB. Το `knn_opt_hw` ξεκίνησε τις εργασίες του στις 01:04:56 (`.jobs`) και τελείωσε το impl_1 στις 01:27:45.
- **Απόφαση για τα bitstreams: σε ουρά, ένα τη φορά.** Δύο μαζί θα ήθελαν περίπου 2 × 3,6 GB, πάνω από τα 6,9 GB που ήταν
  ελεύθερα πριν ανοίξουν τα GUI, και θα μοιράζονταν τους 2 πυρήνες. Οι C synthesis/simulation της γραμμής εντολών τρέχουν κι
  αυτές μία τη φορά.

## Φάκελοι των σχεδίων (Α4, Α9)
Workspace `C:\Labs\askhsh6_ws` (έξω από το repository). Σε κάθε `designs\<σχέδιο>`: `src` = όλο το `Source_codes/hls/src` (με το
`tanh/`), `tb` = όλο το `Source_codes/hls/tb`, 15 αρχεία.
- `base`: αυτούσιο (`diff -rq` χωρίς καμία διαφορά).
- `D1`–`D4`: το `network.cpp` του `material/F05_ex6_solutions/1G/<D1_pipeline_inner|D2_pipeline_outer|D3_partition|D4_unroll2>/`
  χωρίς τις γραμμές σχολίων που πρόσθεσε η F05 (D1: 1, D2: 2, D3: 2, D4: 4 γραμμές). Με `diff` έναντι του `Source_codes`: μόνο
  προσθήκες γραμμών `#pragma HLS` (D1, D2: 5· D3: 10· D4: 16) και στα D3, D4 μία κενή γραμμή μετά τα `ARRAY_PARTITION`· CRLF όπως
  το αρχικό. Όλα τα άλλα αρχεία ίδια.

## Αντίγραφα του κώδικα που χρησιμοποιήθηκε (18/12)
- `designs/D1_network.cpp` … `designs/D4_network.cpp`: ακριβώς τα `network.cpp` των `C:\Labs\askhsh6_ws\designs\D1`–`D4` (D4 = το
  τελικό σχέδιο, R05). Έναντι του `Source_codes/hls/src/network.cpp` μόνο προσθήκες: D1 5, D2 5, D3 11, D4 17 γραμμές (οι
  γραμμές `#pragma HLS` και, στα D3 και D4, μία κενή γραμμή).
- Τα `b3`–`b10` είναι το `designs\D4` με μόνη αλλαγή `#define GAN_BITS <n>` στο `src\network.h` (R04, R07).
- Ο host: `designs\sw` = `Source_codes/sw/src` αυτούσιο (ίδιο hash, R03).
