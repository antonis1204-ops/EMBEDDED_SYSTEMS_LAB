# R15 — 2Β και 2Γ (10 bit): το notebook στο Jupyter με το bitstream 4

- Ημερομηνία: 18/12/2026, μετά το R13· Download 01:15. Τα `plot_output_b10.ipynb`, `gan_b10.bit`, `gan_b10.hwh` ανέβηκαν στον φάκελο `gan` μετά το R13. Ίδια διάταξη με το R13. Οδηγία του βήματος (δεν ελέγχεται από τα αρχεία): πρώτα το notebook των 4 bit και Kernel → Shut Down Kernel σε αυτό.
  `plot_output_b10.ipynb` (ίδιο με το `plot_output_b8.ipynb` εκτός από `Overlay("gan_b10.bit")`), `gan_b10.bit` και `gan_b10.hwh`
  (bitstream 4, R12). Run All Cells, αποθήκευση, Download (`plot_output_b10.ipynb` εδώ, με τις εξόδους). Έξοδοι και εικόνες με
  `scripts/read_notebook.py`.

## Αποτελέσματα
Κελί 1: `dict_keys(['forward_propagation_0', 'zynq_ultra_ps_e_0'])`.
```
 idx  max error  mean error  PSNR (dB)
  10          5       0.119      54.09
  11          5       0.175      52.56
  12          4       0.112      53.77

all 1000 images (generated half): max error 10, mean error 0.261, PSNR 50.37 dB
```
- Ίδια με την πρόβλεψη της F05 (ΣΗΜΕΙΩΣΕΙΣ §7).
- Εικόνες (`plot_output_b10_img1–3.png`): Software και Hardware δεν διακρίνονται με το μάτι για τα idx 10, 11, 12. `img4`: η
  «gallery» των idx 0–15 του Hardware.
