# R16 — Έλεγχος: η C simulation δίνει τις ίδιες εικόνες με την πλακέτα (2Α, 2Β, 2Γ)

- Ημερομηνία: 18/12/2026, τοπική συνεδρία, μετά το τέλος των runs στην πλακέτα (ο φοιτητής δεν θα έχει ξανά πρόσβαση σε αυτήν).
- `tb_output_b3.txt` … `tb_output_b10.txt`: αυτούσια τα `tb_output.txt` της C simulation κάθε σχεδίου (`Software Results;Hardware
  Results`, 20 εικόνες × 392 γραμμές, οι εικόνες 0–19 του `data.txt`). Πηγές: `C:\Labs\askhsh6_ws\cli\b{3,4,5,6,7,9,10}\` και
  `C:\Labs\askhsh6_ws\gan_D4\` (8 bit· ίδιο SHA-256 με του gan_base, R01) `\forward_propagation\hls\csim\build\tb_output.txt`· κάθε
  αντίγραφο έχει ίδιο hash με την πηγή του, και το `forward_propagation_csim.log` της πηγής γράφει το αντίστοιχο `BITS = n`.
  Η στήλη SW είναι η αναφορά σε C (`sw_reference.h`), η στήλη HW η έξοδος της `forward_propagation` σε `ap_fixed`.
- `scripts/csim_vs_board.py` (καθαρή Python, χωρίς numpy): για τα idx 10, 11, 12 ξαναϋπολογίζει το SW του notebook από το
  `weights_sw.npz` (float32, όπως το `sw_forward` του notebook), παίρνει το HW από τη στήλη HW του `tb_output`, και υπολογίζει τις
  μετρικές του κελιού «Quality Metrics» του notebook (ολόκληρη εικόνα 28×28: πάνω μισό από το `data.txt`).

## Αποτέλεσμα (`csim_vs_board_output.txt`)
Και στις 9 περιπτώσεις (4, 8, 10 bit × idx 10, 11, 12) max error, mean error και PSNR είναι **ίδια** με το notebook στην πλακέτα
(R13, R14, R15), π.χ. 8 bit idx 10: πλακέτα 16 / 0.486 / 42.68 dB, csim 16 / 0.486 / 42.68 dB.

Άρα οι έξοδοι του IP στην πλακέτα για αυτές τις εικόνες είναι ίδιες με της C simulation, και οι εικόνες ή οι μετρικές των idx 10–12
(και των εικόνων 0–19, για κάθε bits από 3 ως 10) μπορούν να ξαναφτιαχτούν χωρίς την πλακέτα από αυτά τα αρχεία, το `data.txt` και
το `weights_sw.npz`.
