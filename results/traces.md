# Rastros de resolução (semente 0)

## Caso 1: LTN + MaxSAT(degree) — tabuleiro 'medium' do template, inconsistente (0 soluções)

Tabuleiro 10 do benchmark (medium), 4 pistas, 0 solução(ões) segundo força bruta.

**Tabuleiro inicial:**

```
. . | . 1
3 . | . .
------+------
. 2 | . .
. . | 3 .
```

### Iteração 1 do MaxSAT

Pistas usadas nesta iteração:

```
. . | . 1
3 . | . .
------+------
. 2 | . .
. . | 3 .
```

Trace do LTN (2000 iterações, 32.84s):

| iter | perda | sat(R1..R4) | R1 | R2 | R3 | R4 | violações |
|---|---|---|---|---|---|---|---|
| 10 | 8.848 | 0.740 | 0.740 | 0.740 | 0.740 | 0.740 | 37 |
| 260 | 1.127 | 0.804 | 0.782 | 0.810 | 0.814 | 0.811 | 8 |
| 510 | 0.441 | 0.871 | 0.870 | 0.866 | 0.875 | 0.874 | 8 |
| 760 | 0.280 | 0.878 | 0.878 | 0.873 | 0.883 | 0.881 | 8 |
| 1010 | 0.216 | 0.881 | 0.879 | 0.874 | 0.886 | 0.883 | 8 |
| 1260 | 0.183 | 0.882 | 0.880 | 0.875 | 0.888 | 0.884 | 8 |
| 1510 | 0.164 | 0.882 | 0.881 | 0.876 | 0.888 | 0.884 | 8 |
| 1760 | 0.153 | 0.882 | 0.881 | 0.876 | 0.889 | 0.884 | 8 |
| 2000 | 0.145 | 0.883 | 0.881 | 0.876 | 0.889 | 0.884 | 8 |

Solução proposta:

```
2 3 | 4 1
3 1 | 2 3
------+------
4 2 | 1 4
1 4 | 3 2
```

- Violações de R1–R4: **8** {'R2': 4, 'R4': 4}
- Heurística **degree** reseta a(s) pista(s): **(2,1)**

### Iteração 2 do MaxSAT

Pistas usadas nesta iteração:

```
. . | . 1
. . | . .
------+------
. 2 | . .
. . | 3 .
```

Trace do LTN (200 iterações, 2.96s):

| iter | perda | sat(R1..R4) | R1 | R2 | R3 | R4 | violações |
|---|---|---|---|---|---|---|---|
| 10 | 7.187 | 0.742 | 0.742 | 0.742 | 0.742 | 0.742 | 39 |
| 30 | 5.848 | 0.749 | 0.749 | 0.750 | 0.750 | 0.749 | 29 |
| 50 | 4.742 | 0.751 | 0.750 | 0.751 | 0.751 | 0.751 | 27 |
| 70 | 3.861 | 0.751 | 0.751 | 0.752 | 0.751 | 0.751 | 20 |
| 90 | 3.174 | 0.752 | 0.752 | 0.752 | 0.752 | 0.752 | 14 |
| 110 | 2.641 | 0.753 | 0.753 | 0.754 | 0.753 | 0.753 | 14 |
| 130 | 2.227 | 0.755 | 0.755 | 0.755 | 0.755 | 0.755 | 16 |
| 150 | 1.903 | 0.757 | 0.757 | 0.758 | 0.758 | 0.757 | 16 |
| 170 | 1.647 | 0.761 | 0.761 | 0.762 | 0.761 | 0.762 | 16 |
| 190 | 1.439 | 0.768 | 0.767 | 0.769 | 0.768 | 0.769 | 6 |
| 200 | 1.348 | 0.773 | 0.772 | 0.774 | 0.773 | 0.774 | 0 |

Solução proposta:

```
2 3 | 4 1
4 1 | 2 3
------+------
3 2 | 1 4
1 4 | 3 2
```

- Violações de R1–R4: **0** 
- Nenhuma violação: FIM.

**Resultado:** resolvido em 2 iteração(ões) do MaxSAT, 1 reparo(s) — pistas relaxadas: (2,1)=3; tempo total 36.95s.

**Solução final:**

```
2 3 | 4 1
4 1 | 2 3
------+------
3 2 | 1 4
1 4 | 3 2
```

## Caso 2: LBM + MaxSAT(greedy) — tabuleiro 'hard' do template, inconsistente (0 soluções)

Tabuleiro 20 do benchmark (hard), 4 pistas, 0 solução(ões) segundo força bruta.

**Tabuleiro inicial:**

```
. . | . 2
1 . | . .
------+------
. . | 3 .
. . | 4 .
```

### Iteração 1 do MaxSAT

Pistas usadas nesta iteração:

```
. . | . 2
1 . | . .
------+------
. . | 3 .
. . | 4 .
```

Trace do LBM (60000 passos de SA, 4.69s):

| passo SA | energia | cláusulas violadas |
|---|---|---|
| 0 | 360.0 | 36 |
| 2500 | 40.0 | 4 |
| 5000 | 40.0 | 4 |
| 7500 | 40.0 | 4 |
| 10000 | 40.0 | 4 |
| 12500 | 40.0 | 4 |
| 15000 | 40.0 | 4 |
| 17500 | 40.0 | 4 |
| 20000 | 40.0 | 4 |

Solução proposta:

```
3 4 | 1 2
1 2 | 4 3
------+------
4 1 | 3 2
2 3 | 4 1
```

- Violações de R1–R4: **4** {'R3': 4}
- Heurística **greedy** reseta a(s) pista(s): **(1,4)**

### Iteração 2 do MaxSAT

Pistas usadas nesta iteração:

```
. . | . .
1 . | . .
------+------
. . | 3 .
. . | 4 .
```

Trace do LBM (20223 passos de SA, 0.96s):

| passo SA | energia | cláusulas violadas |
|---|---|---|
| 0 | 440.0 | 44 |
| 223 | 0.0 | 0 |

Solução proposta:

```
2 3 | 1 4
1 4 | 2 3
------+------
4 1 | 3 2
3 2 | 4 1
```

- Violações de R1–R4: **0** 
- Nenhuma violação: FIM.

**Resultado:** resolvido em 2 iteração(ões) do MaxSAT, 1 reparo(s) — pistas relaxadas: (1,4)=2; tempo total 5.65s.

**Solução final:**

```
2 3 | 1 4
1 4 | 2 3
------+------
4 1 | 3 2
3 2 | 4 1
```

## Caso 3: LBM + MaxSAT(random) — tabuleiro 'hard' gerado, inconsistente (0 soluções)

Tabuleiro 24 do benchmark (hard), 4 pistas, 0 solução(ões) segundo força bruta.

**Tabuleiro inicial:**

```
. . | . .
. 3 | . .
------+------
4 . | 1 .
. 2 | . .
```

### Iteração 1 do MaxSAT

Pistas usadas nesta iteração:

```
. . | . .
. 3 | . .
------+------
4 . | 1 .
. 2 | . .
```

Trace do LBM (60000 passos de SA, 3.76s):

| passo SA | energia | cláusulas violadas |
|---|---|---|
| 0 | 380.0 | 38 |
| 2500 | 40.0 | 4 |
| 5000 | 40.0 | 4 |
| 7500 | 40.0 | 4 |
| 10000 | 40.0 | 4 |
| 12500 | 40.0 | 4 |
| 15000 | 40.0 | 4 |
| 17500 | 40.0 | 4 |
| 20000 | 40.0 | 4 |

Solução proposta:

```
1 4 | 2 3
2 3 | 4 1
------+------
4 1 | 1 2
3 2 | 3 4
```

- Violações de R1–R4: **4** {'R2': 4}
- Heurística **random** reseta a(s) pista(s): **(3,3)**

### Iteração 2 do MaxSAT

Pistas usadas nesta iteração:

```
. . | . .
. 3 | . .
------+------
4 . | . .
. 2 | . .
```

Trace do LBM (173 passos de SA, 0.01s):

| passo SA | energia | cláusulas violadas |
|---|---|---|
| 0 | 440.0 | 44 |
| 173 | 0.0 | 0 |

Solução proposta:

```
2 4 | 3 1
1 3 | 4 2
------+------
4 1 | 2 3
3 2 | 1 4
```

- Violações de R1–R4: **0** 
- Nenhuma violação: FIM.

**Resultado:** resolvido em 2 iteração(ões) do MaxSAT, 1 reparo(s) — pistas relaxadas: (3,3)=1; tempo total 3.77s.

**Solução final:**

```
2 4 | 3 1
1 3 | 4 2
------+------
4 1 | 2 3
3 2 | 1 4
```

## Caso 4: LTN + MaxSAT(greedy) — tabuleiro 'easy' com solução única em que o LTN sozinho falha

Tabuleiro 3 do benchmark (easy), 6 pistas, 1 solução(ões) segundo força bruta.

**Tabuleiro inicial:**

```
4 1 | . .
3 . | . 4
------+------
. 4 | . .
1 . | . .
```

### Iteração 1 do MaxSAT

Pistas usadas nesta iteração:

```
4 1 | . .
3 . | . 4
------+------
. 4 | . .
1 . | . .
```

Trace do LTN (2000 iterações, 36.04s):

| iter | perda | sat(R1..R4) | R1 | R2 | R3 | R4 | violações |
|---|---|---|---|---|---|---|---|
| 10 | 13.983 | 0.740 | 0.740 | 0.740 | 0.740 | 0.740 | 20 |
| 260 | 1.675 | 0.822 | 0.826 | 0.823 | 0.812 | 0.827 | 4 |
| 510 | 0.622 | 0.875 | 0.899 | 0.899 | 0.820 | 0.900 | 4 |
| 760 | 0.365 | 0.885 | 0.914 | 0.914 | 0.824 | 0.916 | 4 |
| 1010 | 0.262 | 0.889 | 0.921 | 0.921 | 0.825 | 0.922 | 4 |
| 1260 | 0.210 | 0.891 | 0.925 | 0.925 | 0.826 | 0.926 | 4 |
| 1510 | 0.180 | 0.893 | 0.927 | 0.927 | 0.826 | 0.928 | 4 |
| 1760 | 0.161 | 0.893 | 0.929 | 0.929 | 0.826 | 0.929 | 4 |
| 2000 | 0.148 | 0.894 | 0.930 | 0.930 | 0.826 | 0.930 | 4 |

Solução proposta:

```
4 1 | 3 2
3 2 | 1 4
------+------
2 4 | 3 1
1 3 | 4 2
```

- Violações de R1–R4: **4** {'R3': 4}
- Heurística **greedy** reseta a(s) pista(s): **(2,4)**

### Iteração 2 do MaxSAT

Pistas usadas nesta iteração:

```
4 1 | . .
3 . | . .
------+------
. 4 | . .
1 . | . .
```

Trace do LTN (2000 iterações, 32.51s):

| iter | perda | sat(R1..R4) | R1 | R2 | R3 | R4 | violações |
|---|---|---|---|---|---|---|---|
| 10 | 12.263 | 0.742 | 0.742 | 0.742 | 0.742 | 0.742 | 41 |
| 260 | 1.491 | 0.827 | 0.808 | 0.833 | 0.832 | 0.835 | 8 |
| 510 | 0.557 | 0.877 | 0.821 | 0.902 | 0.902 | 0.903 | 8 |
| 760 | 0.331 | 0.886 | 0.824 | 0.915 | 0.917 | 0.917 | 8 |
| 1010 | 0.242 | 0.890 | 0.825 | 0.921 | 0.923 | 0.923 | 8 |
| 1260 | 0.196 | 0.892 | 0.826 | 0.924 | 0.926 | 0.926 | 8 |
| 1510 | 0.170 | 0.893 | 0.826 | 0.927 | 0.929 | 0.928 | 8 |
| 1760 | 0.153 | 0.894 | 0.827 | 0.928 | 0.930 | 0.929 | 8 |
| 2000 | 0.143 | 0.894 | 0.827 | 0.929 | 0.931 | 0.930 | 8 |

Solução proposta:

```
4 1 | 3 2
3 2 | 1 4
------+------
2 4 | 1 3
1 3 | 4 4
```

- Violações de R1–R4: **8** {'R2': 2, 'R3': 4, 'R4': 2}
- Heurística **greedy** reseta a(s) pista(s): **(4,1)**

### Iteração 3 do MaxSAT

Pistas usadas nesta iteração:

```
4 1 | . .
3 . | . .
------+------
. 4 | . .
. . | . .
```

Trace do LTN (300 iterações, 4.42s):

| iter | perda | sat(R1..R4) | R1 | R2 | R3 | R4 | violações |
|---|---|---|---|---|---|---|---|
| 10 | 10.332 | 0.742 | 0.742 | 0.742 | 0.742 | 0.742 | 26 |
| 40 | 7.624 | 0.750 | 0.751 | 0.750 | 0.750 | 0.750 | 26 |
| 70 | 5.596 | 0.752 | 0.752 | 0.752 | 0.752 | 0.752 | 22 |
| 100 | 4.168 | 0.754 | 0.754 | 0.754 | 0.754 | 0.754 | 22 |
| 130 | 3.183 | 0.757 | 0.757 | 0.757 | 0.757 | 0.757 | 18 |
| 160 | 2.500 | 0.761 | 0.761 | 0.761 | 0.762 | 0.762 | 18 |
| 190 | 2.015 | 0.769 | 0.768 | 0.768 | 0.769 | 0.769 | 12 |
| 220 | 1.656 | 0.782 | 0.781 | 0.782 | 0.782 | 0.783 | 12 |
| 250 | 1.378 | 0.805 | 0.798 | 0.807 | 0.807 | 0.808 | 6 |
| 280 | 1.160 | 0.829 | 0.811 | 0.836 | 0.835 | 0.836 | 6 |
| 300 | 1.044 | 0.841 | 0.817 | 0.851 | 0.849 | 0.851 | 0 |

Solução proposta:

```
4 1 | 3 2
3 2 | 4 1
------+------
2 4 | 1 3
1 3 | 2 4
```

- Violações de R1–R4: **0** 
- Nenhuma violação: FIM.

**Resultado:** resolvido em 3 iteração(ões) do MaxSAT, 2 reparo(s) — pistas relaxadas: (2,4)=4, (4,1)=1; tempo total 72.99s.

**Solução final:**

```
4 1 | 3 2
3 2 | 4 1
------+------
2 4 | 1 3
1 3 | 2 4
```

## Extra: o LBM gera soluções a partir do tabuleiro vazio

Sem nenhuma pista, cada semente amostra uma grade válida diferente da distribuição p(x) ∝ exp(−E(x)):

Semente 0 (535 passos, 0 violações):

```
3 4 | 1 2
1 2 | 3 4
------+------
2 1 | 4 3
4 3 | 2 1
```

Semente 1 (40444 passos, 0 violações):

```
2 1 | 3 4
4 3 | 1 2
------+------
3 2 | 4 1
1 4 | 2 3
```

Semente 2 (244 passos, 0 violações):

```
4 3 | 2 1
1 2 | 3 4
------+------
3 1 | 4 2
2 4 | 1 3
```
