# R08 — 1Δ: το Synthesis report του τελικού σχεδίου (gan_D4)

- Ημερομηνία: 17/12/2026, τοπική συνεδρία. Πηγή: `../R05_1C_D4/forward_propagation_csynth_full.rpt` (C SYNTHESIS του `gan_D4` στο
  GUI· ίδιο με το `../R02_1C_csynth/D4_csynth_full.rpt` της γραμμής εντολών). Στο GUI: C SYNTHESIS → REPORTS → Synthesis, ενότητες
  «Performance & Resource Estimates» και «Bind Op Report».

## Latency ανά loop (πίνακας «Performance & Resource Estimates»)

| Module / loop | Iteration latency | II | Trip count | Latency loop | Latency module | Pipelined |
|---|---|---|---|---|---|---|
| read_input | 5 | 1 | 98 | 101 | 103 | yes |
| layer_1 | 2 | 1 | 196 | 196 | 198 | yes |
| layer_2 | 2 | 1 | 50 | 50 | 52 | yes |
| layer_3 | 5 | 1 | 196 | 199 | 201 | yes |
| forward_propagation (όλο) | – | interval 577 | – | – | 576 | no |

- Το `layer_1_act` δεν φαίνεται ως loop: ξεδιπλώθηκε ολόκληρο (`HLS 214-186 Unrolling loop 'layer_1_act' … completely with a
  factor of 30`), οπότε τα 30 ReLU γίνονται μαζί. Τα εσωτερικά loops των layers ξεδιπλώθηκαν από το PIPELINE (HLS 214-291).
- Το μεγαλύτερο latency έχει το **layer_3** (201 κύκλοι το module, 199 το loop), με το layer_1 πολύ κοντά (198 / 196): ίδιες
  επαναλήψεις (196) με II = 1, αλλά μεγαλύτερο iteration latency στο layer_3 (5 έναντι 2). Ποιες πράξεις προσθέτουν τους 3
  κύκλους δεν το γράφει το report. Στο Bind Op Report, από τα modules των τριών layers μόνο του layer_3 έχει, εκτός από mul, add,
  select και συγκρίσεις, και πράξεις ctlz, shl, sub, xor, and, sparsemux· στον κώδικα, μετά το άθροισμα του layer_3 υπάρχουν η
  `tanh_hw` και το `.to_float()`.
- Όλα τα loops έχουν Pipelined = yes και `Final II = 1` (HLS 200-1470). Η συνάρτηση συνολικά δεν είναι pipelined (Pipeline =
  no, interval = latency + 1): μια νέα κλήση ξεκινά μόνο αφού τελειώσει η προηγούμενη.

## Bind Op Report
DSP ανά module: `forward_propagation` 130 = `layer_3` 100 + `layer_2` 30 (`layer_1` 0, `read_input` 0).

| Module | Op | Πλήθος | Impl | DSP | Παράδειγμα (Name, Variable) |
|---|---|---|---|---|---|
| layer_1 | mul | 60 | auto | 0 (σε LUT) | `mul_8s_10s_18_1_1_U16`, `mul_ln70` (γρ. 70: `xbuf[i] * W1[i][j]`) |
| layer_2 | mul | 30 | auto | 30 (1 ο καθένας) | `mul_16ns_10s_26_1_1_U140`, `mul_ln86` (γρ. 86: `layer_1_out[j] * W2[j][i]`) |
| layer_3 | mul | 100 | auto | 100 (1 ο καθένας) | `mul_17s_10s_27_1_1_U202`, `mul_ln98` (γρ. 98: `layer_2_out[j] * W3[j][i]`) |
| layer_1 / 2 / 3 | add | 121 / 26 / 55 | fabric | 0 | αθροίσματα των layers |
| όλα | select, setlt/seteq/setgt/setne (συγκρίσεις), sub, xor, and, or, shl, ashr, ctlz, bitselect, sparsemux, fpext | – | auto, fabric, auto_sel, auto_pipe, onehotencoding_realdef | 0 | ReLU, όρια της tanh, μετατροπές float ↔ `ap_fixed`, επιλογή από τους χωρισμένους πίνακες |

Σύνολο 190 πολλαπλασιασμοί (`mul`), όλοι με latency 0. **Τα περισσότερα DSP τα χρειάζεται ο πολλαπλασιασμός του layer_3**
(`layer_2_out[j] * W3[j][i]`, 17 × 10 bit): 100 DSP, ένα για καθέναν από τους 2 × 50 πολλαπλασιασμούς που γίνονται σε κάθε κύκλο
(unroll 2 × 50 όροι). Οι 60 πολλαπλασιασμοί του layer_1 (8 × 10 bit) έγιναν σε LUT, χωρίς DSP. Τα DSP μπαίνουν μόνο σε `mul`.
