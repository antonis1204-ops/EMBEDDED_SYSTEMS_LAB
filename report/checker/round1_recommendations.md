# Lab 5 (HLS RS): Report review recommendations

**Overall:** about 9.5/10 as is. All 8 parts of the assignment are answered, and none of the roughly 60 recomputed figures is wrong. Nothing critical needs fixing; the items below are what separates the report from a 10.

---

## 🟡 Important (affect the grade)

### 1. Imprecise II = 1 statement (1Γ, problem 1, p.3)
Current: «Το II = 1 επιτυγχάνεται όταν οι επαναλήψεις δεν εξαρτώνται η μία από την άλλη.»
As a general rule this is wrong. A dependence through a 1-cycle operation still allows II = 1; what limits II is the latency of the operation in the dependence chain.
Suggested:
> «Όταν μια επανάληψη χρειάζεται αποτέλεσμα της προηγούμενης, το II δεν μπορεί να είναι μικρότερο από τους κύκλους της πράξης που δημιουργεί την εξάρτηση. Η πρόσθεση float χρειάζεται αρκετούς κύκλους στα 100 MHz.»

### 2. Pareto definition is missing the strictness condition (1Δ)
Suggested:
> «Ένα σχέδιο είναι σημείο Pareto όταν κανένα άλλο δεν έχει λιγότερους ή ίσους πόρους και λιγότερους ή ίσους κύκλους, με τουλάχιστον ένα από τα δύο αυστηρά μικρότερο.»

Your Pareto points don't change; they were verified with a script.

### 3. The 1.2 GHz ARM clock is unverified
It doesn't appear in either assignment PDF, and the ARM cycle counts in 1Β and Q3 depend on it. Confirm it from the APU clock in Vivado's Clock Configuration tab or from `XPAR_CPU_CORE_CLOCK_FREQ_HZ` in xparameters.h, and say in the report where it comes from.

### 4. The introduction doesn't describe the application, and "RS" is never defined
Suggested addition:
> «Η εφαρμογή προτείνει τις 10 ταινίες που μοιάζουν περισσότερο με την ταινία με id 0 (Toy Story, 1995), με τον αλγόριθμο KNN σε υποσύνολο του MovieLens. Στο FPGA μεταφέρουμε τον υπολογισμό των ευκλείδειων αποστάσεων της ταινίας 0 από 1.024 ταινίες, με 32 βαθμολογίες χρηστών η καθεμία.»

### 5. Q3 needs more on the microarchitecture (the assignment emphasizes it)
- **Why the additions stay serial:** float addition isn't associative, so GCC keeps the order of the sum. It would reorder it only with `-ffast-math`. Suggested:
  > «Ο compiler δεν αλλάζει τη σειρά των προσθέσεων, γιατί η πρόσθεση float δεν είναι προσεταιριστική· με άλλη σειρά θα άλλαζαν τα τελευταία bits του αποτελέσματος. Θα το έκανε μόνο με -ffast-math.»
- **Caches:** the dataset is 32,768 floats = 128 KB, more than the 32 KB L1 data cache, so it's served from L2 (1 MB on the ZU3EG). Confirm both sizes in UG1085 before writing them.

### 6. Q4: explain 187.5 MHz, and why you stopped at 200 MHz
- The assignment's screenshot shows PL0 at 99.999985 MHz with divisors 15×1, so the PLL runs at about 1,500 MHz. 200 MHz would need a divisor of 7.5, so Vivado chose 1500/8 = 187.5 MHz. Suggested:
  > «Το PL0 παράγεται από PLL περίπου 1.500 MHz με ακέραιο διαιρέτη (στα 100 MHz, 1.500/15). Τα 200 MHz θα ήθελαν διαιρέτη 7,5, οπότε το Vivado έδωσε 1.500/8 = 187,5 MHz.»
- The estimated period (3.650 ns) sits exactly at the limit. Either explain why you didn't go higher, or try something like 250 MHz.

### 7. Why D7 is built on D6 and not on D5
D5 is the Pareto point with fewer resources. Explain the choice in one sentence.

### 8. Q2: DTYPE1 is unsigned (`ap_ufixed`), but the difference can be negative
If the code subtracts directly in DTYPE1, the result is still correct because of AP_WRAP: the square modulo 2^INT_BITS is preserved as long as the sum fits. Add one sentence either way. A grader is likely to ask.

### 9. D2: why II stayed at 2 even with RAM_1WnR
The text says the array was replicated so it could give "τόσες αναγνώσεις", yet II = 2. Check the binding in the synthesis report and state why there still weren't 32 reads per cycle.

### 10. Evidence for the host overhead of about 11.6 μs (p.6)
At the moment this is stated as fact. Add:
> «Η διαφορά μένει σχεδόν ίδια σε μs (11,6 μs στα 100 MHz και 11,3 μs στα 187,5 MHz) και όχι σε κύκλους, οπότε προέρχεται κυρίως από τον ARM.»

### 11. Grey shading on the cover
The course title, the names and «ΟΜΑΔΑ 20» show a grey background (Word field shading) in the PDF, and it will print. Turn off field shading before exporting.

### 12. Figure 1 caption
- Explain the **grey dots** (designs that can be implemented but aren't Pareto) and the **red dots** (the Pareto points).
- In the LUT, FF and DSP plots, label D3 separately, as in the BRAM plot. Right now it's hidden under the grey dots.

---

## 🟢 Minor

| # | Where | Change |
|---|---|---|
| 1 | 1Γ, problem 4 | «του δοσμένου κώδικα» → «οι ρυθμίσεις της εκφώνησης» (`max_widen_bitwidth` is set in `hls_config.cfg`), unless it's also a pragma in your code |
| 2 | Q2 (2 places) | «τον testbench» → «το testbench» |
| 3 | 1Γ | Use one spelling: `RAM_1WnR` (the text has `RAM_1WNR`) |
| 4 | 1Γ, problem 2 | «870 αντί για 58 BRAM_18K» → add «για τον πίνακα» (Table 5 shows 882/69 for the whole design) |
| 5 | 1Δ | «Τα D3–D6 έχουν τους ίδιους κύκλους» → «σχεδόν τους ίδιους (35.024–35.025)» |
| 6 | Before Table 6 | «ένα bit λιγότερο σε κάθε μέρος»: also mention 8,2 (two bits fewer) |
| 7 | Introduction | The Vitis Unified IDE doesn't "include Vivado"; the **Vitis installer package** includes both |
| 8 | 1Α | «κρατά πολύ περισσότερους κύκλους» → «διαρκεί…», with the numbers (13 vs 3–4 cycles) |
| 9 | 1Α (optional) | Mention that `syn.compile.pipeline_loops=0` explains why nothing was pipelined automatically |
| 10 | Q4 (optional) | DATAFLOW could overlap loading with computing (about 1,300 cycles); for the 8-bit idea, quantify it: 16 values per 128-bit transfer instead of 4 |

---

## What's already fine (no changes needed)
- **Numbers:** every number, speedup and cycle conversion was recomputed and is correct.
- **Pareto points:** D0/D5/D7 (LUT, FF, BRAM) and D0/D7 (DSP) are correct.
- **Spelling:** 0 spelling or accent errors (Hunspell el_GR plus a manual read).
- **AI detection:** low risk. First person plural, quoted tool messages, objdump output, and specific values throughout.
