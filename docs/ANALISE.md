# Análise Crítica — Trabalho 3

**Equipe:** Romário Andrade, Gabriel Rodrigues e Joshua Tadeu
**Repositório:** <https://github.com/RomarioAndrade/trabalho3-sudoku>

> Todos os números deste documento vêm de `results/results.csv` (720 execuções:
> 30 tabuleiros × 3 sementes × {LTN, LBM, LTN+MaxSAT, LBM+MaxSAT} × 3 heurísticas)
> e podem ser regenerados com os comandos da seção "Como rodar os experimentos"
> do `README.md`. As tabelas completas estão em `results/comparacao.md` e os
> rastros completos em `results/traces.md`.

## 1. Contexto e abordagens — por Romário Andrade

O Sudoku é um problema de **raciocínio**, e não de busca cega, porque a solução
é determinada por uma base de conhecimento: 64 variáveis proposicionais
x_{r,c,k} e 448 cláusulas (R1–R4) que dizem que cada célula, linha, coluna e
bloco tem cada número exatamente uma vez, mais uma cláusula unitária por pista
(R5). Resolver é encontrar um modelo dessa KB.

Implementamos três formas de raciocinar sobre a **mesma KB**:

- **LTN** (raciocínio por diferenciação): as 64 variáveis viram graus de verdade
  em [0, 1]; as regras viram fórmulas fuzzy (t-norma produto, implicação de
  Reichenbach, quantificadores por média); o otimizador Adam ajusta os graus de
  verdade para maximizar a satisfação da KB, e a solução sai por argmax.
- **LBM** (raciocínio por amostragem): cada cláusula vira uma penalidade
  φᵢ(x) = ∏(1 − val(ℓ)), e a energia é E(x) = λ Σ φᵢ(x). Amostramos de
  p(x) ∝ exp(−E(x)/τ) por simulated annealing (Metropolis-Hastings).
- **MaxSAT repair** (raciocínio simbólico): R1–R4 são cláusulas *hard* e as
  pistas são *soft*. Quando o solver devolve uma solução que viola a KB, uma
  heurística escolhe qual pista relaxar, e o solver é chamado de novo.

O LBM é **generativo** porque define uma distribuição de probabilidade sobre
todas as configurações x, e não uma função que mapeia entrada em saída. A
energia é zero exatamente nos modelos da KB, então eles são os estados mais
prováveis; amostrar dessa distribuição é *gerar* soluções. Sem nenhuma pista,
o LBM gera uma grade válida diferente para cada semente (seção 4, caso extra);
as pistas apenas condicionam a distribuição.

## 2. Resultados — por Gabriel Rodrigues

**Benchmark.** 30 tabuleiros: os 6 do template mais 24 gerados com semente fixa
(`sudoku/generate_benchmark.py`). Fácil = 6 pistas e solução única; médio = 4
pistas e solução única (inclui 1 tabuleiro inconsistente que veio do template);
difícil = 4 pistas, sendo 5 tabuleiros **inconsistentes** (0 soluções, só
resolvíveis relaxando pistas) e 5 com 2 a 6 soluções. Contamos as soluções de
cada tabuleiro por força bruta, o que nos dá um gabarito independente dos três
métodos.

**Métricas.** "Resolvidos" = solução final sem nenhuma violação de R1–R4.
Como o MaxSAT pode relaxar pistas, também medimos "respeitando as pistas" =
resolvidos sem alterar nenhuma pista original. Cada linha agrega 10 tabuleiros
× 3 sementes = 30 execuções.

### 2.1 Tabuleiros fáceis (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais |
|---|---|---|---|---|
| LTN | 24/30 | 24/30 | 6.75 | 1.27 |
| LBM | 29/30 | 29/30 | 1.48 | 0.13 |
| LTN + MaxSAT(degree) | 30/30 | 25/30 | 9.90 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 30/30 | 1.55 | 0.00 |

### 2.2 Tabuleiros médios (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais |
|---|---|---|---|---|
| LTN | 21/30 | 21/30 | 7.49 | 2.43 |
| LBM | 26/30 | 26/30 | 3.05 | 1.30 |
| LTN + MaxSAT(degree) | 30/30 | 23/30 | 12.74 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 26/30 | 2.99 | 0.00 |

Das 30 execuções, 3 são do tabuleiro inconsistente, que nenhum solver puro
consegue resolver: o teto para LTN e LBM é 27/30.

### 2.3 Tabuleiros difíceis (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais |
|---|---|---|---|---|
| LTN | 14/30 | 14/30 | 9.55 | 5.73 |
| LBM | 14/30 | 14/30 | 5.79 | 2.27 |
| LTN + MaxSAT(degree) | 30/30 | 14/30 | 15.06 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 15/30 | 6.12 | 0.00 |

Aqui 15 das 30 execuções são de tabuleiros inconsistentes: o teto dos solvers
puros é 15/30, e os dois ficam em 14/30.

### 2.4 Heurísticas do MaxSAT

| Solver | Heurística | Resolvidos | Respeitando as pistas | Nº médio de reparos | Tempo médio (s) |
|---|---|---|---|---|---|
| LTN | degree | 90/90 | 62/90 | 0.53 | 12.56 |
| LTN | random | 90/90 | 63/90 | 0.47 | 11.70 |
| LTN | greedy | 90/90 | 62/90 | 0.53 | 12.76 |
| LBM | degree | 90/90 | 71/90 | 0.23 | 3.55 |
| LBM | random | 90/90 | 71/90 | 0.23 | 3.46 |
| LBM | greedy | 90/90 | 71/90 | 0.23 | 3.53 |

Nos 6 tabuleiros inconsistentes calculamos por força bruta o **ótimo do
MaxSAT**: o menor número de pistas que precisa ser removido para o tabuleiro
ter solução. Em todos os 6 o ótimo é **1 pista**, e de 2 a 4 das 4 pistas
servem como essa remoção.

| Solver | Heurística | Reparos médios (inconsistentes) | Execuções que atingiram o ótimo |
|---|---|---|---|
| LTN | degree | 1.56 | 10/18 |
| LTN | random | 1.28 | 13/18 |
| LTN | greedy | 1.56 | 10/18 |
| LBM | degree | 1.00 | 18/18 |
| LBM | random | 1.00 | 18/18 |
| LBM | greedy | 1.00 | 18/18 |

## 3. Discussão — por Joshua Tadeu

### 3.1 Comparação direta LTN × LBM

LTN e LBM foram executados com a **mesma semente** em cada tabuleiro, e os
resultados foram comparados par a par (90 pares = 30 tabuleiros × 3 sementes).

**1. Solução idêntica?** Na semente 0, os dois métodos resolveram juntos 20
tabuleiros. Em **17 deles a solução final é idêntica** e em 3 ela difere, e
**as 3 diferenças ocorrem só em tabuleiros com mais de uma solução** (tabuleiros
26, 27 e 29, com 6, 6 e 3 soluções). Nesses casos os dois métodos estão certos,
mas escolheram modelos diferentes da KB. Em todo tabuleiro com solução única
em que os dois resolvem, a solução é a mesma, o que é esperado: só existe um
modelo. Considerando as 3 sementes, as soluções são idênticas em 53 dos 90
pares; dos 37 pares diferentes, 31 envolvem pelo menos uma falha, e nos 6 em
que os dois resolvem o tabuleiro tem várias soluções.

| Tabuleiro | Dificuldade | Nº soluções | LTN | LBM | Células diferentes |
|---|---|---|---|---|---|
| 0, 1, 2, 4, 5, 7, 9 | fácil | 1 | ok | ok | 0 |
| 3 | fácil | 1 | falhou | ok | 2 |
| 6 | fácil | 1 | falhou | ok | 3 |
| 8 | fácil | 1 | falhou | ok | 3 |
| 10 | médio | **0** | falhou | falhou | 3 |
| 11–15, 17–19 | médio | 1 | ok | ok | 0 |
| 16 | médio | 1 | falhou | ok | 2 |
| 20, 22, 23, 24, 25 | difícil | **0** | falhou | falhou | 8, 9, 3, 7, 8 |
| 21 | difícil | 2 | ok | ok | 0 |
| 26 | difícil | 6 | ok | ok | **4** |
| 27 | difícil | 6 | ok | ok | **10** |
| 28 | difícil | 3 | ok | ok | 0 |
| 29 | difícil | 3 | ok | ok | **7** |

(Tabela completa, linha por linha, em `results/comparacao.md`.)

**2. Qual convergiu primeiro?** O **LBM**, em todas as dificuldades: foi mais
rápido em 83 dos 90 pares.

| Dificuldade | LTN (s) | LBM (s) | Só pares em que ambos resolvem: LTN (s) | LBM (s) | LBM mais rápido |
|---|---|---|---|---|---|
| fácil | 6.75 | 1.48 | 3.80 | 0.99 | 28/30 |
| médio | 7.49 | 3.05 | 3.36 | 1.38 | 26/30 |
| difícil | 9.55 | 5.79 | 3.41 | 0.11 | 29/30 |

A diferença diminui com a dificuldade quando olhamos todas as execuções, porque
no difícil há muitos tabuleiros inconsistentes, e aí o LBM gasta o orçamento
inteiro (3 cadeias de 20 000 passos) antes de desistir. Quando os dois
resolvem, o LBM fica mais rápido no difícil (0,11 s): com poucas pistas e várias
soluções, a cadeia acha uma solução em poucas centenas de passos. Parte da
vantagem é de implementação: o LTNtorch tem overhead de ~50 ms por iteração
(cada passo reconstrói as fórmulas), enquanto o SA recalcula, a cada
movimento, só as cláusulas que mencionam as variáveis alteradas.

**3. Estabilidade.** O LBM é mais estável.

| Método | Tabuleiros com solução diferente entre sementes | Tabuleiros em que sucesso/falha muda com a semente | Variância média do tempo (s²) | Variância média das violações residuais |
|---|---|---|---|---|
| LTN | 19/30 | 10/30 | 19.41 | 11.52 |
| LBM | 13/30 | 3/30 | 8.02 | 5.34 |

As soluções do LTN variam com a semente porque a inicialização do tensor é
aleatória: sementes diferentes caem em bacias de atração diferentes, e em 10
tabuleiros a semente decide entre sucesso e falha. No LBM essa sensibilidade
aparece em só 3 tabuleiros. Também importa *onde* a solução varia. Dos 13
tabuleiros em que o LBM muda de resposta, 6 são inconsistentes (cada semente
termina num erro diferente), 5 têm várias soluções (a amostragem sorteia
modelos diferentes da mesma KB, como deve) e só 2 têm solução única. No LTN,
9 dos 19 tabuleiros que variam têm solução única: a semente muda o resultado
mesmo quando só existe uma resposta certa.

**4. Qualidade e matriz de concordância.**

| | LBM resolveu | LBM falhou |
|---|---|---|
| **LTN resolveu** | 57 | 2 |
| **LTN falhou** | 12 | 19 |

Quando os dois resolvem (57 pares), as soluções são **igualmente válidas**:
zero violações de R1–R4 e todas as pistas preservadas; a qualidade é binária
nesse problema. Quando um falha, o outro nem sempre falha junto. Dos 19 pares
em que os dois falham, 18 são os tabuleiros inconsistentes, onde falhar é a
resposta correta, porque não existe solução. Fora deles, as falhas são
praticamente independentes: o LTN falha sozinho em 12 pares e o LBM sozinho em
2. Ou seja, os dois métodos erram em tabuleiros diferentes, o que indica que os
erros vêm do mecanismo de busca de cada um, e não de uma dificuldade intrínseca
do tabuleiro.

**5. Padrão de erro.** Violações por regra somadas nas execuções que falharam:

| Método | Escopo | Falhas | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|---|
| LTN | todas | 31 | 0 (0%) | 100 (35%) | 98 (35%) | 85 (30%) |
| LTN | só tabuleiros com solução | 13 | 0 (0%) | 36 (43%) | 28 (33%) | 20 (24%) |
| LBM | todas | 21 | 7 (6%) | 46 (41%) | 44 (40%) | 14 (13%) |
| LBM | só tabuleiros com solução | 3 | 7 (24%) | 12 (41%) | 6 (21%) | 4 (14%) |

O padrão revela a natureza de cada mecanismo:

- **O LTN nunca viola R1, mas isso é um efeito da decodificação.** O argmax
  escolhe exatamente um número por célula, então R1 é satisfeita por
  construção no tabuleiro discreto. Na lógica fuzzy, R1 costuma ser a regra
  *menos* satisfeita: no caso 1 da seção 4, R1 termina com grau 0,812, contra
  0,885–0,893 das outras. O argmax esconde essa incerteza.
- **Os erros do LTN se espalham por R2, R3 e R4** (35/35/30%). O gradiente
  melhora todas as regras ao mesmo tempo, e o LTN para num mínimo local em que
  nenhuma regra está totalmente satisfeita. O caso 4 mostra isso: o grau de
  verdade de R3 fica parado em 0,826 por 200 iterações, enquanto R1, R2 e R4
  sobem para 0,92. Corrigir as duas colunas em conflito exigiria trocar quatro
  células ao mesmo tempo, passando por um estado de perda maior, e o gradiente
  não faz esse "salto".
- **O LBM é o único que viola R1**, porque trabalha nos 64 bits brutos: uma
  célula pode ficar sem nenhum número ou com dois. Os erros dele se concentram
  em linhas e colunas (R2 + R3 = 81%). Com só 3 falhas em tabuleiros com
  solução, porém, a amostra é pequena demais para uma conclusão forte.

### 3.2 Discussão geral

**6. Quando o LTN foi melhor?** Raramente: só em 2 pares ele resolveu e o LBM
não. A vantagem do LTN é a informação que ele produz: um grau de verdade
contínuo por regra, que mostra *qual* regra está difícil (o R3 parado no caso 4)
mesmo quando o tabuleiro final está errado. Ele também é determinístico para
uma semente fixa e não precisa de calibração de temperatura.

**7. Quando o LBM foi melhor?** Em quase tudo: resolveu mais (69/90 contra
59/90), mais rápido e com menos variância. Três decisões foram essenciais, cada
uma motivada por uma falha que medimos:

- **Pistas presas** (*clamped*), como as unidades visíveis de um RBM durante a
  inferência: sem isso, a cadeia encontrava um Sudoku válido que violava pistas
  e ficava presa nele.
- **Proposta de "mover célula"**, que troca o one-hot da célula inteiro: só com
  flips de um bit, mudar o número de uma célula exige passar por um estado com
  várias violações, e o SA resolvia no máximo 2 de 20 execuções.
- **Temperatura inicial na escala de λ** (τ de 10 a 0,5).

Com essas três mudanças, o LBM passou a resolver 20 de 20 execuções do teste.

**8. Qual heurística teve melhor desempenho?** Com o LBM, as três empatam e
atingem sempre o ótimo (1 reparo). Com o LTN, o **random** foi o melhor (1,28
reparos nos inconsistentes e ótimo em 13/18, contra 1,56 e 10/18). Há duas
razões. Primeiro, nos nossos tabuleiros o ótimo é sempre 1 e a maioria das
pistas serve, então quase qualquer escolha funciona. Segundo, `degree` e
`greedy` são determinísticas e usam a solução errada do solver como sinal:
quando o LTN erra células livres, o conflito aponta para pistas que não são a
causa da inconsistência, e as duas escolhem a mesma pista "errada" (no caso 1,
a `degree` remove (3,2), que sozinha não resolve). A aleatoriedade do `random`
evita repetir esse viés. Na prática, `greedy` e `degree` escolheram sempre a
mesma pista (90 de 90 soluções finais idênticas): com poucas candidatas, o
lookahead de uma célula empata e o desempate é feito pelo grau.

**9. Qual método se beneficia mais do MaxSAT?** Em taxa de solução, o LTN
(59/90 → 90/90, contra 69/90 → 90/90 do LBM). Mas o ganho do LTN é em parte
ilusório: só 62 das 90 soluções do LTN+MaxSAT respeitam as pistas originais.
Dos 72 casos que têm solução de verdade, o LTN+MaxSAT descarta pistas
**corretas** em 10, porque o MaxSAT não distingue "o tabuleiro é inconsistente"
de "o solver falhou", e relaxa pistas nos dois casos (caso 4 da seção 4). O
LBM, que falha pouco em tabuleiros consistentes, descarta uma pista correta só
1 vez em 72. Portanto, o MaxSAT funciona melhor com o solver mais confiável.

**10. O LBM gerou soluções a partir do vazio?** Sim. Com o tabuleiro vazio,
cada semente produziu uma grade válida diferente em 469 a 1 836 passos (seção
4, caso extra). Isso ilustra o caráter generativo: sem evidência, todas as 288
grades válidas têm energia zero e são igualmente prováveis, e o amostrador
sorteia uma. As pistas não "calculam" a resposta; elas condicionam a
distribuição, deixando massa só nos modelos compatíveis.

**11. Limitações.**

- **LTN:**
  - lento por causa do overhead do LTNtorch;
  - sensível à escolha do quantificador existencial: com o `Exists` padrão
    (pMean) o treino estagnava em sat ≈ 0,47, porque a média dá a mesma nota a
    "um número em 1" e a "todos em 0,5". Trocamos pela soma probabilística
    1 − ∏(1 − x);
  - fica preso em mínimos locais;
  - o argmax esconde violações de R1.
- **LBM:**
  - exige calibrar a temperatura e o número de passos;
  - a eficiência depende da proposta de movimento, que tivemos de adaptar ao
    problema;
  - nos tabuleiros inconsistentes gasta o orçamento inteiro antes de desistir.
- **MaxSAT:**
  - é uma heurística de reparo, sem garantia de ótimo;
  - depende do sinal de falha do solver e pode relaxar pistas corretas.
- **Experimento:** a amostra é pequena (30 tabuleiros 4×4), e um SAT solver
  exato resolveria todos instantaneamente. O interesse do trabalho está em
  comparar os *mecanismos* de raciocínio, não em desempenho absoluto.

## 4. Trace de resolução (obrigatório) — por Romário Andrade

Quatro casos completos com semente 0 (gerados por `python -m sudoku.traces`;
versão integral, com todas as linhas dos traces, em `results/traces.md`).
Coordenadas (linha, coluna) de 1 a 4.

### Caso 1 — LTN + MaxSAT(degree), tabuleiro 10 (médio, inconsistente)

Tabuleiro inicial (4 pistas, 0 soluções):

```
. . | . 1
3 . | . .
----+----
. 2 | . .
. . | 3 .
```

| Iteração MaxSAT | Pistas ativas | Trace do LTN (iter: sat → violações) | Violações | Reset |
|---|---|---|---|---|
| 1 | as 4 | 10: 0,750 → 28; 100: 0,851 → 8; 300: 0,865 → 14 (não converge) | 14 (R2: 4, R3: 4, R4: 6) | (3,2) = 2 |
| 2 | 3 | 10: 0,750 → 23; 160: 0,911 → 6; 300: 0,915 → 6 (não converge) | 6 (R2: 2, R3: 2, R4: 2) | (1,4) = 1 |
| 3 | 2 | 10: 0,750 → 24; 80: 0,834 → 6; 100: 0,906 → **0** | **0** | FIM |

Solução final (2 reparos; o ótimo seria 1, removendo (2,1) ou (4,3)):

```
1 4 | 2 3
3 2 | 4 1
----+----
2 3 | 1 4
4 1 | 3 2
```

### Caso 2 — LBM + MaxSAT(greedy), tabuleiro 20 (difícil, inconsistente)

Tabuleiro inicial (4 pistas, 0 soluções):

```
. . | . 2
1 . | . .
----+----
. . | 3 .
. . | 4 .
```

| Iteração MaxSAT | Trace do LBM (passo: energia → violações) | Solução proposta | Violações | Reset |
|---|---|---|---|---|
| 1 | 0: 360 → 36; 2 500: 60 → 6; 5 000 a 20 000: 40 → 4 (3 cadeias, 60 000 passos) | `3412 / 1243 / 4132 / 2341` | 4 (R3: 4) | (1,4) = 2 |
| 2 | 0: 440 → 44; 500: 120 → 12; 690: **0 → 0** | `3214 / 1423 / 4132 / 2341` | **0** | FIM |

Por que é impossível: a coluna 3 tem as pistas 3 e 4 nas linhas 3 e 4, então
o 2 dessa coluna teria de ficar na linha 1 ou 2. Essas duas células estão no
bloco superior direito, que já tem o 2 na pista (1,4). Nenhuma configuração
satisfaz R3 e R4 ao mesmo tempo, e a energia fica parada em 40 (4 cláusulas de
R3). O greedy remove (1,4), e o LBM resolve em 690 passos.
Solução final (1 reparo = ótimo):

```
3 2 | 1 4
1 4 | 2 3
----+----
4 1 | 3 2
2 3 | 4 1
```

### Caso 3 — LBM + MaxSAT(random), tabuleiro 24 (difícil, inconsistente)

Tabuleiro inicial (4 pistas, 0 soluções):

```
. . | . .
. 3 | . .
----+----
4 . | 1 .
. 2 | . .
```

| Iteração MaxSAT | Trace do LBM (passo: energia → violações) | Solução proposta | Violações | Reset |
|---|---|---|---|---|
| 1 | 0: 380 → 38; 2 500 a 20 000: 40 → 4 (3 cadeias, 60 000 passos) | `4123 / 2341 / 4312 / 1234` | 4 (R3: 4) | (3,1) = 4 |
| 2 | 0: 460 → 46; 500: 110 → 11; 1 000: 100 → 10; 1 461: **0 → 0** | `2143 / 4321 / 3412 / 1234` | **0** | FIM |

Solução final (1 reparo = ótimo):

```
2 1 | 4 3
4 3 | 2 1
----+----
3 4 | 1 2
1 2 | 3 4
```

### Caso 4 — LTN + MaxSAT(greedy), tabuleiro 3 (fácil, solução única): uma limitação

Tabuleiro inicial (6 pistas, **1 solução**; o tabuleiro é consistente):

```
4 1 | . .
3 . | . 4
----+----
. 4 | . .
1 . | . .
```

| Iteração MaxSAT | Pistas ativas | Trace do LTN (iter: sat, grau de R3 → violações) | Violações | Reset |
|---|---|---|---|---|
| 1 | as 6 | 70: 0,837, R3 0,833 → 4; 100–300: R3 parado em 0,826 → 4 | 4 (R3: 4) | (2,4) = 4 |
| 2 | 5 | 130: 0,885 → 4; 300: 0,893 → 8 | 8 (R2: 2, R3: 4, R4: 2) | (4,1) = 1 |
| 3 | 4 | 100: 0,879 → 4; 300: 0,914 → 6 | 6 (R2: 2, R3: 2, R4: 2) | (3,2) = 4 |
| 4 | 3 | 60: 0,783 → 8; 80: 0,829 → **0** | **0** | FIM |

O LTN fica preso já na primeira iteração (R3 parado em 0,826), num tabuleiro
**que tem solução**. O MaxSAT interpreta a falha como inconsistência e relaxa 3
pistas que estavam **corretas**. A solução final é válida para R1–R4, mas não é
a solução do tabuleiro original: comparada com a solução única
(`4123 / 3214 / 2431 / 1342`), **10 das 16 células** são diferentes. É o
fenômeno discutido na pergunta 9.

```
4 1 | 3 2
3 2 | 4 1
----+----
1 4 | 2 3
2 3 | 1 4
```

### Caso extra — o LBM gerando soluções a partir do tabuleiro vazio

| Semente | Passos de SA | Grade gerada |
|---|---|---|
| 0 | 469 | `3412 / 1234 / 2143 / 4321` |
| 1 | 657 | `3124 / 4213 / 1342 / 2431` |
| 2 | 1 836 | `2431 / 3142 / 4213 / 1324` |

Três grades válidas e diferentes, todas com energia zero: amostras distintas da
mesma distribuição.

## 5. Referências consultadas

- Tran, S., Mota, E., & d'Avila Garcez, A. (2026). *Reasoning in Neurosymbolic AI: Logical Boltzmann Machines.*
- Badreddine, S. et al. (2022). Logic Tensor Networks. *Artificial Intelligence*, 303.
- Hinton, G. (2002). Training products of experts by minimizing contrastive divergence. *Neural Computation*, 14(8).
- Morris, P. (1993). The Breakout Method for Escaping from Local Minima. AAAI.
- Dechter, R. (2003). *Constraint Processing.* Morgan Kaufmann.
- Selman, B., Kautz, H., & Cohen, B. (1994). Noise Strategies for Improving Local Search. AAAI.
- Cai, S., & Lei, Z. (2020). Tailored Local Search for SATLike. AAAI.
- Orvalho, P., Alenyà, G., & Manyà, F. (2026). MaxSAT-Based Feedback for Sudoku. arXiv.
- LTNtorch: <https://github.com/tommasocarraro/LTNtorch> (biblioteca usada; o link do enunciado aponta para a versão TensorFlow).
- Claude (Anthropic), assistente de IA usado no apoio à implementação, nos experimentos e na redação deste documento.
