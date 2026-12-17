# Resultados gerados automaticamente

## Seção 2 — Resultados

Cada tabuleiro foi executado com 3 sementes (0, 1, 2); cada linha agrega 10 tabuleiros x 3 sementes = 30 execuções. 'Resolvidos' = execuções cuja solução final não viola R1–R4. 'Respeitando as pistas' = resolvidos sem alterar nenhuma pista original (o MaxSAT pode relaxar pistas; num tabuleiro inconsistente isso é inevitável, num consistente significa que uma pista correta foi descartada).

### Tabuleiros fáceis (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais (média) | Reparos (média) |
|---|---|---|---|---|---|
| LTN | 25/30 | 25/30 | 25.01 | 1.00 | 0.00 |
| LBM | 23/30 | 23/30 | 4.49 | 1.00 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 26/30 | 35.56 | 0.00 | 0.27 |
| LBM + MaxSAT(degree) | 30/30 | 24/30 | 5.71 | 0.00 | 0.30 |

### Tabuleiros médios (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais (média) | Reparos (média) |
|---|---|---|---|---|---|
| LTN | 20/30 | 20/30 | 35.12 | 2.40 | 0.00 |
| LBM | 10/30 | 10/30 | 7.12 | 3.83 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 22/30 | 73.81 | 0.00 | 0.67 |
| LBM + MaxSAT(degree) | 30/30 | 13/30 | 13.33 | 0.00 | 1.07 |

### Tabuleiros difíceis (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais (média) | Reparos (média) |
|---|---|---|---|---|---|
| LTN | 14/30 | 14/30 | 54.98 | 5.60 | 0.00 |
| LBM | 14/30 | 14/30 | 6.42 | 2.40 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 14/30 | 74.20 | 0.00 | 0.67 |
| LBM + MaxSAT(degree) | 30/30 | 15/30 | 9.59 | 0.00 | 0.77 |

### Heurísticas do MaxSAT

| Solver | Heurística | Resolvidos | Respeitando as pistas | Nº médio de reparos | Reparos (só onde houve reparo) | Iterações do laço (média) | Tempo médio (s) |
|---|---|---|---|---|---|---|---|
| LTN | degree | 90/90 | 62/90 | 0.53 | 1.55 | 1.54 | 61.19 |
| LTN | random | 90/90 | 61/90 | 0.47 | 1.35 | 1.47 | 53.26 |
| LTN | greedy | 90/90 | 62/90 | 0.53 | 1.55 | 1.54 | 60.49 |
| LBM | degree | 90/90 | 52/90 | 0.71 | 1.49 | 1.71 | 9.55 |
| LBM | random | 90/90 | 49/90 | 0.76 | 1.58 | 1.76 | 9.75 |
| LBM | greedy | 90/90 | 52/90 | 0.71 | 1.49 | 1.71 | 9.82 |

### Heurísticas nos tabuleiros inconsistentes (0 soluções)

| Solver | Heurística | Resolvidos | Nº médio de reparos | Tempo médio (s) |
|---|---|---|---|---|
| LTN | degree | 18/18 | 1.44 | 150.79 |
| LTN | random | 18/18 | 1.39 | 137.98 |
| LTN | greedy | 18/18 | 1.44 | 150.42 |
| LBM | degree | 18/18 | 1.28 | 14.92 |
| LBM | random | 18/18 | 1.33 | 15.19 |
| LBM | greedy | 18/18 | 1.28 | 16.95 |

## Seção 3.1 — Comparação direta LTN x LBM

LTN e LBM foram executados com a **mesma semente** em cada tabuleiro. As tabelas abaixo usam os pares (tabuleiro, semente).

### 1. Solução idêntica? (semente 0)

| Tabuleiro | Dificuldade | Pistas | Nº soluções | LTN | LBM | Células diferentes |
|---|---|---|---|---|---|---|
| 0 | easy | 1... / ..4. / .3.. / ...2 | 1 | ok | ok | 0 |
| 1 | easy | ..34 / ..1. / 2... / .3.. | 1 | ok | ok | 0 |
| 2 | easy | .4.2 / .... / 3.4. / ..23 | 1 | ok | ok | 0 |
| 3 | easy | 41.. / 3..4 / .4.. / 1... | 1 | falhou | ok | 2 |
| 4 | easy | 1... / ...4 / ..3. / 324. | 1 | ok | falhou | 2 |
| 5 | easy | .23. / .1.. / 2..4 / ..2. | 1 | ok | ok | 0 |
| 6 | easy | ..2. / ...1 / .312 / ...3 | 1 | ok | ok | 0 |
| 7 | easy | 4.13 / .... / .4.. / 2..4 | 1 | ok | falhou | 6 |
| 8 | easy | .... / 1.2. / 2.3. / ..42 | 1 | falhou | ok | 4 |
| 9 | easy | .3.4 / .2.1 / 2... / ..1. | 1 | ok | ok | 0 |
| 10 | medium | ...1 / 3... / .2.. / ..3. | 0 | falhou | falhou | 3 |
| 11 | medium | 1..4 / .... / ..2. / .3.. | 1 | ok | falhou | 3 |
| 12 | medium | .... / ...1 / 4... / 1.3. | 1 | ok | ok | 0 |
| 13 | medium | 1... / ..3. / .... / 34.. | 1 | ok | falhou | 6 |
| 14 | medium | .42. / .... / 1..4 / .... | 1 | falhou | ok | 3 |
| 15 | medium | .21. / .... / 4..1 / .... | 1 | ok | falhou | 9 |
| 16 | medium | 3..2 / ...1 / .... / .2.. | 1 | falhou | ok | 4 |
| 17 | medium | ..1. / 2... / .... / 3.4. | 1 | ok | ok | 0 |
| 18 | medium | .4.1 / .... / .... / 4.3. | 1 | ok | ok | 0 |
| 19 | medium | ..2. / .1.. / .4.. / ...3 | 1 | ok | falhou | 4 |
| 20 | hard | ...2 / 1... / ..3. / ..4. | 0 | falhou | falhou | 6 |
| 21 | hard | 2... / .1.. / ...3 / ..4. | 2 | ok | ok | 0 |
| 22 | hard | .1.. / .... / ...4 / 32.. | 0 | falhou | falhou | 3 |
| 23 | hard | ..1. / .... / ..3. / 12.. | 0 | falhou | falhou | 7 |
| 24 | hard | .... / .3.. / 4.1. / .2.. | 0 | falhou | falhou | 10 |
| 25 | hard | .1.. / .... / ..13 / 3... | 0 | falhou | falhou | 8 |
| 26 | hard | ...3 / .... / ..2. / .23. | 6 | ok | ok | 4 |
| 27 | hard | 2... / ..42 / ..2. / .... | 6 | ok | ok | 7 |
| 28 | hard | .4.. / ...1 / 3..4 / .... | 3 | ok | ok | 4 |
| 29 | hard | .... / .13. / ..4. / 1... | 3 | ok | ok | 7 |

- Pares em que ambos resolveram: 14; soluções idênticas: 10; diferentes: 4 (todas as diferenças ocorrem em tabuleiros com mais de uma solução: True).
- Considerando as 3 sementes (90 pares): soluções idênticas em 30 pares; média de 3.47 células diferentes.

### 2. Qual convergiu primeiro?

| Dificuldade | Tempo médio LTN (s) | Tempo médio LBM (s) | Só pares resolvidos: LTN (s) | Só pares resolvidos: LBM (s) | LBM mais rápido em |
|---|---|---|---|---|---|
| fácil | 25.01 | 4.49 | 8.06 | 2.17 | 27/30 |
| médio | 35.12 | 7.12 | 9.59 | 2.05 | 19/30 |
| difícil | 54.98 | 6.42 | 10.82 | 1.43 | 30/30 |
| todos | 38.37 | 6.01 | 9.25 | 1.89 | 76/90 |

### 3. Estabilidade (3 sementes)

| Método | Tabuleiros com solução diferente entre sementes | Tabuleiros em que sucesso/falha muda com a semente | Variância média do tempo (s²) | Variância média das violações residuais |
|---|---|---|---|---|
| LTN | 20/30 | 11/30 | 890.072 | 12.578 |
| LBM | 24/30 | 12/30 | 11.064 | 6.189 |

| Método | Dificuldade | Var. tempo (s²) | Var. violações | Soluções distintas (média por tabuleiro) |
|---|---|---|---|---|
| LTN | fácil | 1118.683 | 6.800 | 1.50 |
| LTN | médio | 1263.095 | 13.867 | 1.90 |
| LTN | difícil | 288.439 | 17.067 | 2.50 |
| LBM | fácil | 12.041 | 3.067 | 1.70 |
| LBM | médio | 14.907 | 14.567 | 2.50 |
| LBM | difícil | 6.246 | 0.933 | 2.70 |

### 4. Qualidade e matriz de concordância (todos os pares)

|  | LBM resolveu | LBM falhou |
|---|---|---|
| LTN resolveu | 40 | 19 |
| LTN falhou | 7 | 24 |

- fácil: ambos resolvem 20, só LTN 5, só LBM 3, ambos falham 2 (de 30)
- médio: ambos resolvem 6, só LTN 14, só LBM 4, ambos falham 6 (de 30)
- difícil: ambos resolvem 14, só LTN 0, só LBM 0, ambos falham 16 (de 30)
- Nos tabuleiros inconsistentes (18 pares) ambos falham em 18.
- Quando ambos resolvem (40 pares), as duas soluções têm 0 violações de R1–R4 e respeitam todas as pistas: são igualmente válidas.

### 5. Padrão de erro (violações por regra nas execuções que falharam)

| Método | Escopo | Falhas | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|---|
| LTN | todas as falhas | 31 | 0 (0%) | 98 (36%) | 90 (33%) | 82 (30%) |
| LTN | falhas em tabuleiros com solução | 13 | 0 (0%) | 36 (41%) | 30 (34%) | 22 (25%) |
| LBM | todas as falhas | 43 | 7 (3%) | 92 (42%) | 90 (41%) | 28 (13%) |
| LBM | falhas em tabuleiros com solução | 25 | 7 (6%) | 50 (39%) | 56 (44%) | 14 (11%) |
