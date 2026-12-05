# Precomputed move and evaluation tables for the checkers engine.
# Squares are numbered 0..31 over the dark squares, row-major.

RUN = (0, 0, 3, 8, 16, 28, 45, 45)

R = [s // 4 for s in range(32)]
F = [(s % 4) * 2 + (s // 4) % 2 for s in range(32)]

ST = [-1] * 128
JU = [-1] * 128
for s in range(32):
    r, f = R[s], F[s]
    for d, (dr, df) in enumerate(((1, -1), (1, 1), (-1, -1), (-1, 1))):
        r1, f1 = r + dr, f + df
        if 0 <= r1 < 8 and 0 <= f1 < 8:
            ST[s * 4 + d] = r1 * 4 + (f1 >> 1)
            r2, f2 = r + 2 * dr, f + 2 * df
            if 0 <= r2 < 8 and 0 <= f2 < 8:
                JU[s * 4 + d] = r2 * 4 + (f2 >> 1)

JK = [tuple((1 << ST[s * 4 + d], 1 << JU[s * 4 + d], JU[s * 4 + d])
            for d in range(4) if JU[s * 4 + d] >= 0) for s in range(32)]
JM = [[tuple((1 << ST[s * 4 + d], 1 << JU[s * 4 + d], JU[s * 4 + d])
             for d in range(sd * 2, sd * 2 + 2) if JU[s * 4 + d] >= 0)
       for s in range(32)] for sd in (0, 1)]
SK = [tuple((1 << ST[s * 4 + d], ST[s * 4 + d])
            for d in range(4) if ST[s * 4 + d] >= 0) for s in range(32)]
SM = [[tuple((1 << ST[s * 4 + d],
              s | ST[s * 4 + d] << 5 | (1024 if (ST[s * 4 + d] > 27 if sd == 0 else ST[s * 4 + d] < 4) else 0))
             for d in range(sd * 2, sd * 2 + 2) if ST[s * 4 + d] >= 0)
       for s in range(32)] for sd in (0, 1)]

FBM = [[sum(1 << ST[s * 4 + d] for d in range(sd * 2, sd * 2 + 2) if ST[s * 4 + d] >= 0)
        for s in range(32)] for sd in (0, 1)]
NBM = [sum(1 << ST[s * 4 + d] for d in range(4) if ST[s * 4 + d] >= 0) for s in range(32)]

MP = [0] * 32
KP = [0] * 32
AH = [[0] * 32, [0] * 32]
for s in range(32):
    r, f = R[s], F[s]
    m = r * (r + 1) // 2 + (4 if 2 <= r <= 5 and 2 <= f <= 5 else 0) - (2 if f in (0, 7) else 0)
    if r == 0:
        m += 8 if f in (2, 6) else 4 if f == 4 else 0
    MP[s] = m
    KP[s] = 4 * min(f, 7 - f) + 4 * min(r, 7 - r) - 8
    for t in range(32):
        if R[t] > r and abs(F[t] - f) <= R[t] - r:
            AH[0][s] |= 1 << t
        if R[t] < r and abs(F[t] - f) <= r - R[t]:
            AH[1][s] |= 1 << t

MP2 = [MP, [MP[31 - i] for i in range(32)]]
RUN2 = [[RUN[i // 4] for i in range(32)], [RUN[7 - i // 4] for i in range(32)]]

def _ct(vals):
    return [[sum(vals[8*j+t] for t in range(8) if byte >> t & 1) for byte in range(256)] for j in range(4)]

TBMP = _ct(MP)
TWMP = _ct(MP2[1])
TKP = _ct(KP)
TBR = _ct(RUN2[0])
TBRh = _ct([v >> 1 for v in RUN2[0]])
TWR = _ct(RUN2[1])
TWRh = _ct([v >> 1 for v in RUN2[1]])
