# R13 — 2Α και 2Γ (8 bit): το notebook στο Jupyter του PYNQ με το bitstream 2

- Ημερομηνία: 18/12/2026, Download του εκτελεσμένου notebook 01:01. BOOT = SD, USB-C στη «USB 3.0 DRP I», `http://192.168.3.1:9090` (F01 σ.2). Στη συσκευή USB
  της πλακέτας υπήρχε `delete for mac.txt`· με Windows στον υπολογιστή δεν σβήστηκε (F01 σ.2: σβήνεται μόνο όταν το <OS> είναι το
  λειτουργικό του υπολογιστή) και το Jupyter άνοιξε κανονικά.
- Φάκελος `gan` στο Jupyter: `plot_output_b8.ipynb`, `data.txt`, `weights_sw.npz`, `gan_b8.bit`, `gan_b8.hwh` (bitstream 2, R09)
  και τα αρχεία των 4 bit (των 10 bit ανέβηκαν αργότερα, R15). Run → Run All Cells, αποθήκευση, Download του notebook με τις εξόδους (`plot_output_b8.ipynb` εδώ).
- Notebook (Α7, με `scripts/make_notebooks.py`): το δοσμένο `Source_codes/notebook/plot_output.ipynb` με τρεις αλλαγές:
  `Overlay("gan_b8.bit")`· στο κελί «Quality Metrics» η γραμμή της F05 για όλες τις N = 1000 εικόνες (μόνο το παραγόμενο μισό),
  εγκεκριμένη από τον φοιτητή στις 18/12· το κελί των εικόνων σε `for idx in (10, 11, 12)`. Κανένα νέο σχόλιο.
- Έξοδοι και εικόνες βγήκαν από το αρχείο με `scripts/read_notebook.py` (`plot_output_b8_img1–4.png`).

## Αποτελέσματα
Κελί 1: `dict_keys(['forward_propagation_0', 'zynq_ultra_ps_e_0'])` (το bitstream φορτώθηκε, το IP βρέθηκε).

Κελί «Quality Metrics» (ολόκληρη εικόνα 28×28 για τα idx, μόνο το παραγόμενο μισό για τις 1000):
```
 idx  max error  mean error  PSNR (dB)
  10         16       0.486      42.68
  11         17       0.534      42.57
  12         13       0.247      47.07

all 1000 images (generated half): max error 57, mean error 0.936, PSNR 38.17 dB
```
- Ίδια με την πρόβλεψη της F05 (ΣΗΜΕΙΩΣΕΙΣ §7). Η γραμμή των 1000 εικόνων είναι ίδια με το UART του Μέρους 1 (57 / 38.17 dB,
  R03, R11).
- Εικόνες (input, Software, Hardware): `img1` idx 10 (ψηφίο 0), `img2` idx 11 (6), `img3` idx 12 (9)· το Software και το Hardware
  δεν διακρίνονται με το μάτι. `img4`: η «gallery» των idx 0–15 του Hardware.
