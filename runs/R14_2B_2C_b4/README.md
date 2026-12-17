# R14 — 2Β και 2Γ (4 bit): το notebook στο Jupyter με το bitstream 3

- Ημερομηνία: 18/12/2026, μετά το R13· Download 01:16. Ίδια διάταξη με το R13 (SD boot, φάκελος `gan`). Οδηγία του βήματος (δεν ελέγχεται από τα αρχεία): πρώτα Kernel → Shut Down Kernel στο notebook
  των 8 bit. `plot_output_b4.ipynb` (ίδιο με το `plot_output_b8.ipynb` εκτός από `Overlay("gan_b4.bit")`), `gan_b4.bit` και
  `gan_b4.hwh` (bitstream 3, R10). Run All Cells, αποθήκευση, Download (`plot_output_b4.ipynb` εδώ, με τις εξόδους). Έξοδοι και
  εικόνες με `scripts/read_notebook.py`.

## Αποτελέσματα
Κελί 1: `dict_keys(['forward_propagation_0', 'zynq_ultra_ps_e_0'])`.
```
 idx  max error  mean error  PSNR (dB)
  10        255      15.459      14.05
  11        249      14.198      14.63
  12        255      14.950      13.53

all 1000 images (generated half): max error 255, mean error 20.664, PSNR 12.76 dB
```
- Ίδια με την πρόβλεψη της F05 (ΣΗΜΕΙΩΣΕΙΣ §7).
- Εικόνες (`plot_output_b4_img1–3.png`, input / Software / Hardware): το κάτω μισό του Hardware είναι εμφανώς χαλασμένο σε σχέση με
  το Software. idx 10 (0): το κάτω μέρος του κύκλου έχει κενά και σκόρπια γκρι pixels. idx 11 (6): το κάτω μέρος, ο κύκλος του 6, είναι
  παραμορφωμένο, με κενά και σκόρπια pixels. idx 12 (9): η ουρά έχει κενά και γκρι τμήματα. Το πάνω μισό (είσοδος) είναι ίδιο.
  `img4`: η «gallery» των idx 0–15 του Hardware.
