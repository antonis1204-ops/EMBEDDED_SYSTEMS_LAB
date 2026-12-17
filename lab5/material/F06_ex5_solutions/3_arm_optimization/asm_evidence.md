# Κώδικας μηχανής της SW calcDistances ανά επίπεδο (για την αναφορά)

Παράχθηκε με aarch64 gcc 13 και -mcpu=cortex-a53 πάνω στη συνάρτηση calcDistances του main.cpp. Ο compiler του Vitis μπορεί να έχει λίγο άλλη έκδοση, η εικόνα όμως είναι η ίδια.

| Επίπεδο | Εντολές | Προσβάσεις μνήμης (ldr/str) | Εντολές NEON 4 float |
|---|---|---|---|
| -O0 | 56 | 31 | 0 |
| -O1 | 38 | 11 | 0 |
| -O2 | 37 | 9 | 2 |
| -O3 | 116 | 26 | 16 |

## -O0 εσωτερικός βρόχος (το diff γράφεται στη στοίβα και ξαναδιαβάζεται)
```
	fsub	s0, s1, s0
	str	s0, [sp, 60]
	ldr	s0, [sp, 60]
	fmul	s0, s0, s0
	ldr	s1, [sp, 52]
	fadd	s0, s1, s0
```

## -O2 εσωτερικός βρόχος (αφαίρεση και πολλαπλασιασμός ανά 4 με NEON, η άθροιση μένει μία μία)
```
.L3:
	ldr	q2, [x19, x0]
	ldr	q1, [x20, x0]
	add	x0, x0, 16
	cmp	x0, 128
	fsub	v1.4s, v1.4s, v2.4s
	fmul	v1.4s, v1.4s, v1.4s
	fadd	s0, s0, s1
	dup	s3, v1.s[1]
	dup	s2, v1.s[2]
	dup	s1, v1.s[3]
	fadd	s3, s3, s0
	fadd	s0, s2, s3
	fadd	s0, s0, s1
	bne	.L3
```

## -O3 (ο βρόχος j ξεδιπλώνεται όλος, οι 32 προσθέσεις μένουν σε σειρά)
```
	fsub	v0.4s, v0.4s, v1.4s
	fmul	v0.4s, v0.4s, v0.4s
	fsub	v5.4s, v5.4s, v1.4s
	fsub	v2.4s, v2.4s, v3.4s
	fadd	s4, s8, s0
	fmul	v5.4s, v5.4s, v5.4s
	fmul	v2.4s, v2.4s, v2.4s
	fadd	s4, s4, s6
	fadd	s4, s4, s7
	fadd	s1, s4, s1
	fadd	s1, s1, s5
	fsub	v3.4s, v3.4s, v19.4s
	fadd	s1, s6, s1
	fmul	v3.4s, v3.4s, v3.4s
	fadd	s0, s0, s1
	fadd	s0, s0, s18
	fsub	v5.4s, v4.4s, v5.4s
	fadd	s0, s0, s2
	fmul	v5.4s, v5.4s, v5.4s
	fadd	s0, s0, s17
	fsub	v4.4s, v4.4s, v1.4s
	fadd	s0, s0, s16
	fmul	v4.4s, v4.4s, v4.4s
	fadd	s0, s0, s7
```
