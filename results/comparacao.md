# Resultados gerados automaticamente

## Seção 2 — Resultados

Cada tabuleiro foi executado com 3 sementes (0, 1, 2); cada linha agrega 10 tabuleiros x 3 sementes = 30 execuções. 'Resolvidos' = execuções cuja solução final não viola R1–R4. 'Respeitando as pistas' = resolvidos sem alterar nenhuma pista original (o MaxSAT pode relaxar pistas; num tabuleiro inconsistente isso é inevitável, num consistente significa que uma pista correta foi descartada).

### Tabuleiros fáceis (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais (média) | Reparos (média) |
|---|---|---|---|---|---|
| LTN | 24/30 | 24/30 | 6.75 | 1.27 | 0.00 |
| LBM | 29/30 | 29/30 | 1.48 | 0.13 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 25/30 | 9.90 | 0.00 | 0.33 |
| LBM + MaxSAT(degree) | 30/30 | 30/30 | 1.55 | 0.00 | 0.03 |

### Tabuleiros médios (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais (média) | Reparos (média) |
|---|---|---|---|---|---|
| LTN | 21/30 | 21/30 | 7.49 | 2.43 | 0.00 |
| LBM | 26/30 | 26/30 | 3.05 | 1.30 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 23/30 | 12.74 | 0.00 | 0.53 |
| LBM + MaxSAT(degree) | 30/30 | 26/30 | 2.99 | 0.00 | 0.13 |

### Tabuleiros difíceis (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais (média) | Reparos (média) |
|---|---|---|---|---|---|
| LTN | 14/30 | 14/30 | 9.55 | 5.73 | 0.00 |
| LBM | 14/30 | 14/30 | 5.79 | 2.27 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 14/30 | 15.06 | 0.00 | 0.73 |
| LBM + MaxSAT(degree) | 30/30 | 15/30 | 6.12 | 0.00 | 0.53 |

### Heurísticas do MaxSAT

| Solver | Heurística | Resolvidos | Respeitando as pistas | Nº médio de reparos | Reparos (só onde houve reparo) | Iterações do laço (média) | Tempo médio (s) |
|---|---|---|---|---|---|---|---|
| LTN | degree | 90/90 | 62/90 | 0.53 | 1.55 | 1.53 | 12.56 |
| LTN | random | 90/90 | 63/90 | 0.47 | 1.35 | 1.47 | 11.70 |
| LTN | greedy | 90/90 | 62/90 | 0.53 | 1.55 | 1.53 | 12.76 |
| LBM | degree | 90/90 | 71/90 | 0.23 | 1.00 | 1.23 | 3.55 |
| LBM | random | 90/90 | 71/90 | 0.23 | 1.00 | 1.23 | 3.46 |
| LBM | greedy | 90/90 | 71/90 | 0.23 | 1.00 | 1.23 | 3.53 |

### Heurísticas nos tabuleiros inconsistentes (0 soluções)

| Solver | Heurística | Resolvidos | Nº médio de reparos | Tempo médio (s) |
|---|---|---|---|---|
| LTN | degree | 18/18 | 1.56 | 29.25 |
| LTN | random | 18/18 | 1.28 | 25.78 |
| LTN | greedy | 18/18 | 1.56 | 29.48 |
| LBM | degree | 18/18 | 1.00 | 12.04 |
| LBM | random | 18/18 | 1.00 | 11.94 |
| LBM | greedy | 18/18 | 1.00 | 12.06 |

## Seção 3.1 — Comparação direta LTN x LBM

LTN e LBM foram executados com a **mesma semente** em cada tabuleiro. As tabelas abaixo usam os pares (tabuleiro, semente).

### 1. Solução idêntica? (semente 0)

| Tabuleiro | Dificuldade | Pistas | Nº soluções | LTN | LBM | Células diferentes |
|---|---|---|---|---|---|---|
| 0 | easy | 1... / ..4. / .3.. / ...2 | 1 | ok | ok | 0 |
| 1 | easy | ..34 / ..1. / 2... / .3.. | 1 | ok | ok | 0 |
| 2 | easy | .4.2 / .... / 3.4. / ..23 | 1 | ok | ok | 0 |
| 3 | easy | 41.. / 3..4 / .4.. / 1... | 1 | falhou | ok | 2 |
| 4 | easy | 1... / ...4 / ..3. / 324. | 1 | ok | ok | 0 |
| 5 | easy | .23. / .1.. / 2..4 / ..2. | 1 | ok | ok | 0 |
| 6 | easy | ..2. / ...1 / .312 / ...3 | 1 | falhou | ok | 3 |
| 7 | easy | 4.13 / .... / .4.. / 2..4 | 1 | ok | ok | 0 |
| 8 | easy | .... / 1.2. / 2.3. / ..42 | 1 | falhou | ok | 3 |
| 9 | easy | .3.4 / .2.1 / 2... / ..1. | 1 | ok | ok | 0 |
| 10 | medium | ...1 / 3... / .2.. / ..3. | 0 | falhou | falhou | 3 |
| 11 | medium | 1..4 / .... / ..2. / .3.. | 1 | ok | ok | 0 |
| 12 | medium | .... / ...1 / 4... / 1.3. | 1 | ok | ok | 0 |
| 13 | medium | 1... / ..3. / .... / 34.. | 1 | ok | ok | 0 |
| 14 | medium | .42. / .... / 1..4 / .... | 1 | ok | ok | 0 |
| 15 | medium | .21. / .... / 4..1 / .... | 1 | ok | ok | 0 |
| 16 | medium | 3..2 / ...1 / .... / .2.. | 1 | falhou | ok | 2 |
| 17 | medium | ..1. / 2... / .... / 3.4. | 1 | ok | ok | 0 |
| 18 | medium | .4.1 / .... / .... / 4.3. | 1 | ok | ok | 0 |
| 19 | medium | ..2. / .1.. / .4.. / ...3 | 1 | ok | ok | 0 |
| 20 | hard | ...2 / 1... / ..3. / ..4. | 0 | falhou | falhou | 8 |
| 21 | hard | 2... / .1.. / ...3 / ..4. | 2 | ok | ok | 0 |
| 22 | hard | .1.. / .... / ...4 / 32.. | 0 | falhou | falhou | 9 |
| 23 | hard | ..1. / .... / ..3. / 12.. | 0 | falhou | falhou | 3 |
| 24 | hard | .... / .3.. / 4.1. / .2.. | 0 | falhou | falhou | 7 |
| 25 | hard | .1.. / .... / ..13 / 3... | 0 | falhou | falhou | 8 |
| 26 | hard | ...3 / .... / ..2. / .23. | 6 | ok | ok | 4 |
| 27 | hard | 2... / ..42 / ..2. / .... | 6 | ok | ok | 10 |
| 28 | hard | .4.. / ...1 / 3..4 / .... | 3 | ok | ok | 0 |
| 29 | hard | .... / .13. / ..4. / 1... | 3 | ok | ok | 7 |

- Pares em que ambos resolveram: 20; soluções idênticas: 17; diferentes: 3 (todas as diferenças ocorrem em tabuleiros com mais de uma solução: True).
- Considerando as 3 sementes (90 pares): soluções idênticas em 53 pares; média de 2.29 células diferentes.

### 2. Qual convergiu primeiro?

| Dificuldade | Tempo médio LTN (s) | Tempo médio LBM (s) | Só pares resolvidos: LTN (s) | Só pares resolvidos: LBM (s) | LBM mais rápido em |
|---|---|---|---|---|---|
| fácil | 6.75 | 1.48 | 3.80 | 0.99 | 28/30 |
| médio | 7.49 | 3.05 | 3.36 | 1.38 | 26/30 |
| difícil | 9.55 | 5.79 | 3.41 | 0.11 | 29/30 |
| todos | 7.93 | 3.44 | 3.56 | 0.93 | 83/90 |

### 3. Estabilidade (3 sementes)

| Método | Tabuleiros com solução diferente entre sementes | Tabuleiros em que sucesso/falha muda com a semente | Variância média do tempo (s²) | Variância média das violações residuais |
|---|---|---|---|---|
| LTN | 19/30 | 10/30 | 19.414 | 11.522 |
| LBM | 13/30 | 3/30 | 8.023 | 5.344 |

| Método | Dificuldade | Var. tempo (s²) | Var. violações | Soluções distintas (média por tabuleiro) |
|---|---|---|---|---|
| LTN | fácil | 28.002 | 6.267 | 1.60 |
| LTN | médio | 25.881 | 11.900 | 1.80 |
| LTN | difícil | 4.359 | 16.400 | 2.50 |
| LBM | fácil | 10.909 | 0.533 | 1.10 |
| LBM | médio | 10.315 | 14.700 | 1.20 |
| LBM | difícil | 2.844 | 0.800 | 2.70 |

### 4. Qualidade e matriz de concordância (todos os pares)

|  | LBM resolveu | LBM falhou |
|---|---|---|
| LTN resolveu | 57 | 2 |
| LTN falhou | 12 | 19 |

- fácil: ambos resolvem 24, só LTN 0, só LBM 5, ambos falham 1 (de 30)
- médio: ambos resolvem 20, só LTN 1, só LBM 6, ambos falham 3 (de 30)
- difícil: ambos resolvem 13, só LTN 1, só LBM 1, ambos falham 15 (de 30)
- Nos tabuleiros inconsistentes (18 pares) ambos falham em 18.
- Quando ambos resolvem (57 pares), as duas soluções têm 0 violações de R1–R4 e respeitam todas as pistas: são igualmente válidas.

### 5. Padrão de erro (violações por regra nas execuções que falharam)

| Método | Escopo | Falhas | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|---|
| LTN | todas as falhas | 31 | 0 (0%) | 100 (35%) | 98 (35%) | 85 (30%) |
| LTN | falhas em tabuleiros com solução | 13 | 0 (0%) | 36 (43%) | 28 (33%) | 20 (24%) |
| LBM | todas as falhas | 21 | 7 (6%) | 46 (41%) | 44 (40%) | 14 (13%) |
| LBM | falhas em tabuleiros com solução | 3 | 7 (24%) | 12 (41%) | 6 (21%) | 4 (14%) |
