# R17 — Ερώτηση Κρίσεως (προαιρετική): χρόνος μίας κλήσης του IP από την Python

- Ημερομηνία: 18/12/2026, Download 01:34. Έγκριση του φοιτητή (18/12: «ναι, κάνε τη μέτρηση της Python πριν κλείσω την
  πλακέτα»), μετά από πρόταση της τοπικής συνεδρίας με βάση την F05 (`Krisi/README.md`). Η εκφώνηση δεν το ζητά.
- Πλακέτα σε SD boot, Jupyter (R13). Στον φάκελο `gan`: Duplicate του `plot_output_b8.ipynb` → `plot_output_b8-Copy1.ipynb`, ένα νέο
  κελί στο τέλος, Run All Cells, αποθήκευση, Download (`plot_output_b8-Copy1.ipynb` εδώ). Το notebook που παραδίδεται δεν άλλαξε.
- Έλεγχος του αρχείου: τα πρώτα 11 κελιά είναι ίδια με του `../R13_2A_2C_b8/plot_output_b8.ipynb`· το μόνο νέο κελί είναι:
  ```
  print(f"HW call from Python: mean {np.mean(t)*1e6:.2f} us, median {np.median(t)*1e6:.2f} us, min {np.min(t)*1e6:.2f} us, max {np.max(t)*1e6:.2f} us over {len(t)} calls")
  ```
  Εκτέλεση με τη σειρά 1–6. Οι μετρικές ίδιες με το R13 (idx 10: 16 / 0.486 / 42.68 dB … 1000 εικόνες: 57 / 0.936 / 38.17 dB),
  άρα φορτώθηκε το bitstream 2 (`gan_b8.bit`).

## Αποτέλεσμα
```
HW call from Python: mean 73.90 us, median 72.78 us, min 62.91 us, max 439.29 us over 1000 calls
```

## Τι μετρά το καθένα (από τον κώδικα)
- Python (`t` του κελιού «HW Image Generation» του δοσμένου notebook): για κάθε εικόνα το `hw_one(i)`, δηλαδή δύο `write64` (4
  `ip.write` για τις διευθύνσεις των `x`, `y`), `ip.write(AP_CTRL, 1)` και polling με `ip.read` ως το `ap_done`. Το flush των
  buffers γίνεται μία φορά πριν από τον βρόχο και το `invalidate` μία φορά μετά, έξω από τη μέτρηση.
- C++ (`main.cpp`, R11): `Hardware time / image` 7.81 μs με το ίδιο bitstream, που για κάθε εικόνα περιλαμβάνει και το
  `Xil_DCacheFlushRange` της εισόδου και της εξόδου και το `Xil_DCacheInvalidateRange` (ΣΗΜΕΙΩΣΕΙΣ §4.4).
- Λόγος των μέσων χρόνων: 73.90 / 7.81 = 9.46, ενώ η μέτρηση της Python δεν περιλαμβάνει τις εντολές της cache που περιλαμβάνει
  η C++.
