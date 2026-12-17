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
  Critério de parada: a cada 10 iterações o argmax é checado contra R1–R4, e o
  treino para quando não há violações ou ao atingir `max_iter` = 2000 (lr =
  0,01, os padrões do template). Usamos a grade discreta, e não um limiar de
  sat, porque o sat nunca chega a 1 e um sat alto não garante grade válida.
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

**Parâmetros.** Todos os experimentos usam os valores padrão do template: LTN
com lr = 0,01 e até 2000 iterações; LBM com τ de 5 a 0,05 e até 3 cadeias de
20 000 passos (λ = 10); MaxSAT com até 10 iterações e uma pista por reparo.

**Métricas.** "Resolvidos" = solução final sem nenhuma violação de R1–R4.
Como o MaxSAT pode relaxar pistas, também medimos "respeitando as pistas" =
resolvidos sem alterar nenhuma pista original. Cada linha agrega 10 tabuleiros
× 3 sementes = 30 execuções.

### 2.1 Tabuleiros fáceis (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais |
|---|---|---|---|---|
| LTN | 25/30 | 25/30 | 25.01 | 1.00 |
| LBM | 23/30 | 23/30 | 4.49 | 1.00 |
| LTN + MaxSAT(degree) | 30/30 | 26/30 | 35.56 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 24/30 | 5.71 | 0.00 |

### 2.2 Tabuleiros médios (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais |
|---|---|---|---|---|
| LTN | 20/30 | 20/30 | 35.12 | 2.40 |
| LBM | 10/30 | 10/30 | 7.12 | 3.83 |
| LTN + MaxSAT(degree) | 30/30 | 22/30 | 73.81 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 13/30 | 13.33 | 0.00 |

Das 30 execuções, 3 são do tabuleiro inconsistente, que nenhum solver puro
consegue resolver: o teto para LTN e LBM é 27/30. O LBM fica bem abaixo dele.

### 2.3 Tabuleiros difíceis (10)

| Método | Resolvidos | Respeitando as pistas | Tempo médio (s) | Violações residuais |
|---|---|---|---|---|
| LTN | 14/30 | 14/30 | 54.98 | 5.60 |
| LBM | 14/30 | 14/30 | 6.42 | 2.40 |
| LTN + MaxSAT(degree) | 30/30 | 14/30 | 74.20 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 15/30 | 9.59 | 0.00 |

Aqui 15 das 30 execuções são de tabuleiros inconsistentes: o teto dos solvers
puros é 15/30, e os dois ficam em 14/30.

O `timeout` de 120 s do template não interrompe o solver, só marca a execução
(coluna `timed_out`). Isso aconteceu em 41 execuções, todas com LTN: 2 do LTN
puro e 39 do LTN + MaxSAT, que pode chamar o LTN várias vezes com até 2000
iterações cada (a mais longa levou 464 s).

### 2.4 Heurísticas do MaxSAT

| Solver | Heurística | Resolvidos | Respeitando as pistas | Nº médio de reparos | Tempo médio (s) |
|---|---|---|---|---|---|
| LTN | degree | 90/90 | 62/90 | 0.53 | 61.19 |
| LTN | random | 90/90 | 61/90 | 0.47 | 53.26 |
| LTN | greedy | 90/90 | 62/90 | 0.53 | 60.49 |
| LBM | degree | 90/90 | 52/90 | 0.71 | 9.55 |
| LBM | random | 90/90 | 49/90 | 0.76 | 9.75 |
| LBM | greedy | 90/90 | 52/90 | 0.71 | 9.82 |

Nos 6 tabuleiros inconsistentes calculamos por força bruta o **ótimo do
MaxSAT**: o menor número de pistas que precisa ser removido para o tabuleiro
ter solução. Em todos os 6 o ótimo é **1 pista**, e de 2 a 4 das 4 pistas
servem como essa remoção.

| Solver | Heurística | Reparos médios (inconsistentes) | Execuções que atingiram o ótimo | Pior caso |
|---|---|---|---|---|
| LTN | degree | 1.44 | 13/18 | 4 reparos |
| LTN | random | 1.39 | 11/18 | 2 reparos |
| LTN | greedy | 1.44 | 13/18 | 4 reparos |
| LBM | degree | 1.28 | 14/18 | 3 reparos |
| LBM | random | 1.33 | 12/18 | 2 reparos |
| LBM | greedy | 1.28 | 14/18 | 3 reparos |

## 3. Discussão — por Joshua Tadeu

### 3.1 Comparação direta LTN × LBM

LTN e LBM foram executados com a **mesma semente** em cada tabuleiro, e os
resultados foram comparados par a par (90 pares = 30 tabuleiros × 3 sementes).

**1. Solução idêntica?** Na semente 0, os dois métodos resolveram juntos 14
tabuleiros. Em **10 deles a solução final é idêntica** e em 4 ela difere, e
**as 4 diferenças ocorrem só em tabuleiros com mais de uma solução** (tabuleiros
26, 27, 28 e 29, com 6, 6, 3 e 3 soluções). Nesses casos os dois métodos estão
certos, mas escolheram modelos diferentes da KB. Em todo tabuleiro com solução
única em que os dois resolvem, a solução é a mesma, o que é esperado: só existe
um modelo. Considerando as 3 sementes, as soluções são idênticas em 30 dos 90
pares; dos 60 pares diferentes, 50 envolvem pelo menos uma falha, e nos 10 em
que os dois resolvem o tabuleiro tem várias soluções.

| Tabuleiro | Dificuldade | Nº soluções | LTN | LBM | Células diferentes |
|---|---|---|---|---|---|
| 0, 1, 2, 5, 6, 9 | fácil | 1 | ok | ok | 0 |
| 3, 8 | fácil | 1 | falhou | ok | 2, 4 |
| 4, 7 | fácil | 1 | ok | falhou | 2, 6 |
| 10 | médio | **0** | falhou | falhou | 3 |
| 12, 17, 18 | médio | 1 | ok | ok | 0 |
| 11, 13, 15, 19 | médio | 1 | ok | falhou | 3, 6, 9, 4 |
| 14, 16 | médio | 1 | falhou | ok | 3, 4 |
| 20, 22, 23, 24, 25 | difícil | **0** | falhou | falhou | 6, 3, 7, 10, 8 |
| 21 | difícil | 2 | ok | ok | 0 |
| 26 | difícil | 6 | ok | ok | **4** |
| 27 | difícil | 6 | ok | ok | **7** |
| 28 | difícil | 3 | ok | ok | **4** |
| 29 | difícil | 3 | ok | ok | **7** |

(Tabela completa, linha por linha, em `results/comparacao.md`.)

**2. Qual convergiu primeiro?** O **LBM**, em todas as dificuldades: foi mais
rápido em 76 dos 90 pares, com tempo médio de 6,0 s contra 38,4 s do LTN.

| Dificuldade | LTN (s) | LBM (s) | Só pares em que ambos resolvem: LTN (s) | LBM (s) | LBM mais rápido |
|---|---|---|---|---|---|
| fácil | 25.01 | 4.49 | 8.06 | 2.17 | 27/30 |
| médio | 35.12 | 7.12 | 9.59 | 2.05 | 19/30 |
| difícil | 54.98 | 6.42 | 10.82 | 1.43 | 30/30 |

O custo do LTN vem do número de iterações. Com lr = 0,01, as execuções que
convergem usam em média 194 iterações (máximo 440), e cada iteração do LTNtorch
leva ~47 ms (cada passo reconstrói as fórmulas): cerca de 9 s quando dá certo.
Quando falha, o LTN gasta as 2000 iterações inteiras, ~95 s. O LBM desiste
mais barato: 3 cadeias de 20 000 passos levam poucos segundos, porque o SA
recalcula, a cada movimento, só as cláusulas que mencionam as variáveis
alteradas. No nível médio a vantagem do LBM cai (19/30) porque ele falha mais
ali e gasta o orçamento inteiro, enquanto o LTN converge em vários desses
tabuleiros.

**3. Estabilidade.** Em tempo, o LBM é muito mais estável; em resultado, os
dois dependem da semente de forma parecida.

| Método | Tabuleiros com solução diferente entre sementes | Tabuleiros em que sucesso/falha muda com a semente | Variância média do tempo (s²) | Variância média das violações residuais |
|---|---|---|---|---|
| LTN | 20/30 | 11/30 | 890.07 | 12.58 |
| LBM | 24/30 | 12/30 | 11.06 | 6.19 |

A variância de tempo do LTN é enorme porque o tempo é quase binário: ~9 s se
converge, ~95 s se esgota as 2000 iterações, e a semente decide em qual caso
ele cai. As soluções variam com a semente nos dois métodos. No LTN, a
inicialização aleatória do tensor leva a bacias de atração diferentes; no LBM,
a cadeia é aleatória por definição. Dos 24 tabuleiros em que o LBM muda de
resposta, 6 são inconsistentes (cada semente termina num erro diferente), 4
têm várias soluções (a amostragem sorteia modelos diferentes, como deve) e 14
têm solução única, ou seja, em pelo menos uma semente ele falhou. No LTN os
números são 6, 4 e 10. Em tabuleiros com solução única, a semente decide entre
sucesso e falha em 10 tabuleiros no LTN e em 11 no LBM.

**4. Qualidade e matriz de concordância.**

| | LBM resolveu | LBM falhou |
|---|---|---|
| **LTN resolveu** | 40 | 19 |
| **LTN falhou** | 7 | 24 |

Quando os dois resolvem (40 pares), as soluções são **igualmente válidas**:
zero violações de R1–R4 e todas as pistas preservadas; a qualidade é binária
nesse problema. Dos 24 pares em que os dois falham, 18 são os tabuleiros
inconsistentes, onde falhar é a resposta correta, porque não existe solução.
Fora deles, os métodos erram em lugares diferentes: o LTN resolve sozinho 19
pares e o LBM sozinho 7, todos em tabuleiros com solução única. A maior
diferença está no nível médio (14 pares só do LTN contra 4 só do LBM). Os erros
vêm do mecanismo de busca de cada um, e não de uma dificuldade intrínseca do
tabuleiro.

**5. Padrão de erro.** Violações por regra somadas nas execuções que falharam:

| Método | Escopo | Falhas | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|---|
| LTN | todas | 31 | 0 (0%) | 98 (36%) | 90 (33%) | 82 (30%) |
| LTN | só tabuleiros com solução | 13 | 0 (0%) | 36 (41%) | 30 (34%) | 22 (25%) |
| LBM | todas | 43 | 7 (3%) | 92 (42%) | 90 (41%) | 28 (13%) |
| LBM | só tabuleiros com solução | 25 | 7 (6%) | 50 (39%) | 56 (44%) | 14 (11%) |

O padrão revela a natureza de cada mecanismo:

- **O LTN nunca viola R1, mas isso é um efeito da decodificação.** O argmax
  escolhe exatamente um número por célula, então R1 é satisfeita por
  construção no tabuleiro discreto. Na lógica fuzzy, R1 costuma ser a regra
  *menos* satisfeita: na iteração 2 do caso 4 da seção 4, R1 termina com grau
  0,827, contra 0,929–0,931 das outras. O argmax esconde essa incerteza.
- **Os erros do LTN se espalham por R2, R3 e R4** (36/33/30%). O gradiente
  melhora todas as regras ao mesmo tempo, e o LTN para num mínimo local em que
  nenhuma regra está totalmente satisfeita. O caso 4 mostra isso: o grau de verdade
  de R3 fica parado em ~0,82 da iteração 510 à 2000, enquanto R1, R2 e R4 sobem
  para 0,93.
  Corrigir as duas colunas em conflito exigiria trocar duas células ao mesmo
  tempo, passando por um estado de perda maior, e o gradiente não faz esse
  "salto".
- **O LBM é o único que viola R1**, porque trabalha nos 64 bits brutos: uma
  célula pode ficar sem nenhum número ou com dois. Os erros dele se concentram
  em linhas e colunas (R2 + R3 = 83%) e quase não aparecem nos blocos (11–13%).

### 3.2 Discussão geral

**6. Quando o LTN foi melhor?** Em taxa de solução: resolveu 59/90 contra 47/90
do LBM, e resolveu sozinho 19 pares (contra 7 do LBM), quase todos no nível
médio. Com os parâmetros do template, o gradiente é mais confiável que o
recozimento. Além disso, o LTN produz um grau de verdade contínuo por regra,
que mostra *qual* regra está difícil (o R3 parado no caso 4) mesmo quando o
tabuleiro final está errado, e não precisa de calibração de temperatura.

**7. Quando o LBM foi melhor?** Em tempo e estabilidade de tempo: foi mais
rápido em 76 dos 90 pares (6,0 s contra 38,4 s em média), com variância de
tempo de 11 s² contra 890 s². Duas decisões foram essenciais para ele
funcionar, cada uma motivada por uma falha que medimos:

- **Pistas presas** (*clamped*), como as unidades visíveis de um RBM durante a
  inferência: sem isso, a cadeia encontrava um Sudoku válido que violava pistas
  e ficava presa nele.
- **Proposta de "mover célula"**, que troca o one-hot da célula inteiro: só com
  flips de um bit, mudar o número de uma célula exige passar por um estado com
  várias violações, e o SA resolvia no máximo 2 de 20 execuções.

A temperatura é o hiperparâmetro mais sensível do LBM. Com o τ do template (5
→ 0,05) ele resolve 47/90. Numa rodada anterior, idêntica exceto por τ de 10 a
0,5, ele resolvia 69/90. Como λ = 10, cada cláusula violada custa 10 de
energia; começar com τ da ordem de λ deixa a cadeia aceitar movimentos que
pioram a energia por mais tempo antes de congelar, e ela escapa de mais
mínimos locais. Com τ terminando em 0,05 a cadeia congela cedo, e as falhas se
concentram no nível médio (17 das 25 falhas em tabuleiros com solução).

**8. Qual heurística teve melhor desempenho?** Nenhuma domina. `degree` e
`greedy` atingem o ótimo mais vezes nos inconsistentes (13/18 com o LTN e
14/18 com o LBM), mas às vezes erram feio, com 3 ou 4 reparos. `random` atinge
o ótimo menos vezes (11/18 e 12/18), mas nunca passa de 2 reparos, e por isso
tem média parecida. Há duas razões. Primeiro, nos nossos tabuleiros o ótimo é
sempre 1 e a maioria das pistas serve, então quase qualquer escolha funciona.
Segundo, `degree` e `greedy` são determinísticas e usam a solução errada do
solver como sinal: quando o solver erra células livres, o conflito pode
apontar para uma pista que não é a causa da inconsistência, e as duas insistem
nela. Na prática, `greedy` e `degree` escolheram sempre a mesma pista (90 de 90
soluções finais idênticas, com os dois solvers): com poucas candidatas, o
lookahead de uma célula empata e o desempate é feito pelo grau.

**9. Qual método se beneficia mais do MaxSAT?** Em taxa de solução, o LBM
(47/90 → 90/90, contra 59/90 → 90/90 do LTN). Mas o ganho do LBM é em boa parte
ilusório: só 52 das 90 soluções do LBM+MaxSAT respeitam as pistas originais,
contra 62 do LTN+MaxSAT. Dos 72 casos que têm solução de verdade, o LBM+MaxSAT
termina alterando uma pista **correta** em 20 e o LTN+MaxSAT em 10, porque o
MaxSAT não distingue "o tabuleiro é inconsistente" de "o solver falhou", e
relaxa pistas nos dois casos (caso 4 da seção 4). Cada falha do solver num
tabuleiro consistente vira um "reparo" desnecessário. Portanto, o MaxSAT
funciona melhor com o solver mais confiável, que aqui é o LTN.

**10. O LBM gerou soluções a partir do vazio?** Sim. Com o tabuleiro vazio,
cada semente produziu uma grade válida diferente em 244 a 40 444 passos (seção
4, caso extra). Isso ilustra o caráter generativo: sem evidência, todas as 288
grades válidas têm energia zero e são igualmente prováveis, e o amostrador
sorteia uma. As pistas não "calculam" a resposta; elas condicionam a
distribuição, deixando massa só nos modelos compatíveis.

**11. Limitações.**

- **LTN:**
  - lento: ~47 ms por iteração no LTNtorch e, com lr = 0,01, até 2000
    iterações por chamada; 41 execuções passaram do timeout de 120 s;
  - sensível à escolha do quantificador existencial: com o `Exists` padrão
    (pMean) o treino estagnava em sat ≈ 0,47, porque a média dá a mesma nota a
    "um número em 1" e a "todos em 0,5". Trocamos pela soma probabilística
    1 − ∏(1 − x);
  - fica preso em mínimos locais, e mais iterações não resolvem: falhar custa
    o orçamento inteiro;
  - o argmax esconde violações de R1.
- **LBM:**
  - muito sensível à temperatura (47/90 com o τ do template contra 69/90 com
    τ de 10 a 0,5);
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

Quatro casos completos com semente 0, gerados por `python -m sudoku.traces`
com os parâmetros do template. A versão integral, com todas as linhas dos
traces, está em `results/traces.md`. Coordenadas (linha, coluna) de 1 a 4.

### Como ler os traces

Em todos os casos o laço é o mesmo:

1. o solver (LTN ou LBM) roda com as pistas ativas e propõe uma grade;
2. contamos as cláusulas de R1–R4 que essa grade viola;
3. se forem 0, o laço termina e essa grade é a solução final;
4. se não, o MaxSAT escolhe uma pista, remove essa pista e volta ao passo 1.

Cada regra (R1–R4) tem dois tipos de cláusula:

- **"pelo menos um"**, com 4 literais. Exemplo: `x[1,3,2] ∨ x[2,3,2] ∨ x[3,3,2] ∨ x[4,3,2]`,
  ou seja, "a coluna 3 tem um 2";
- **"no máximo um"**, com 2 literais. Exemplo: `¬x[2,3,4] ∨ ¬x[4,3,4]`, ou seja,
  "(2,3) e (4,3) não são ambas 4".

Um número **repetido** numa linha, coluna ou bloco viola uma cláusula "no máximo
um". O número que ficou **faltando** viola uma "pelo menos um". Por isso cada erro
custa 2 cláusulas e as violações aparecem sempre em números pares.

| Símbolo | Significado |
|---|---|
| `[4]` | pista ativa (cláusula unitária de R5) |
| `4*` | valor repetido na linha, coluna ou bloco: viola uma cláusula "no máximo um" |
| `(4)` | célula cuja pista foi removida pelo MaxSAT |
| `×` | célula onde o número analisado não pode ficar |
| `█` | uma cláusula violada (no LBM, cada uma vale 10 de energia) |

**Resumo dos quatro casos:**

| Caso | Solver + heurística | Tabuleiro | Soluções | Onde está a contradição | Reparos | Ótimo |
|---|---|---|---|---|---|---|
| 1 | LTN + degree | 10 (médio) | 0 | o 3 da linha 1 não tem lugar | **1** ✅ | 1 |
| 2 | LBM + greedy | 20 (difícil) | 0 | o 2 da coluna 3 não tem lugar | **1** ✅ | 1 |
| 3 | LBM + random | 24 (difícil) | 0 | a célula (3,2) não tem candidato | **1** ✅ | 1 |
| 4 | LTN + greedy | 3 (fácil) | **1** | nenhuma: o LTN travou | 2 ❌ | 0 |

### Caso 1 — LTN + MaxSAT(degree), tabuleiro 10 (médio, sem solução)

**Por que não tem solução.** A linha 1 precisa de um 3, e nenhuma das 4 células
pode recebê-lo:

- (1,1): a coluna 1 já tem o 3 da pista (2,1);
- (1,2): está no mesmo bloco da pista (2,1);
- (1,3): a coluna 3 já tem o 3 da pista (4,3);
- (1,4): é a pista 1.

```
Tabuleiro 10               Onde o 3 da linha 1 poderia ir

 .   .  │  .  [1]           ×   ×  │  ×  [1]
[3]  .  │  .   .           [3]  .  │  .   .
────────┼─────────         ────────┼─────────
 .  [2] │  .   .            .  [2] │  .   .
 .   .  │ [3]  .            .   .  │ [3]  .

```

**Iterações do MaxSAT** (cada tabuleiro é a grade que o LTN propôs com as pistas daquela iteração):

```
Iteração 1 (4 pistas)      Iteração 2 (3 pistas)

 2   3* │  4  [1]           2   3  │  4  [1]
[3]* 1  │  2   3*          (4)  1  │  2   3
────────┼─────────         ────────┼─────────
 4* [2] │  1   4*           3  [2] │  1   4
 1   4* │ [3]  2            1   4  │ [3]  2

8 violações (R2: 4 · R4: 4)0 violações ✓
degree remove (2,1)=3      FIM = solução final
                           (1 reparo, ótimo)
```

**Cláusulas violadas na iteração 1.** O LTN coloca o 3 da linha 1 em (1,2), a
única célula que não está bloqueada por uma coluna. Isso repete o 3 no bloco
superior esquerdo, e o erro se propaga para as linhas 2 e 3 e o bloco inferior
esquerdo:

| Regra | Cláusula violada | Por quê |
|---|---|---|
| R4 (bloco sup. esq.) | `¬x[1,2,3] ∨ ¬x[2,1,3]` | 3 repetido em (1,2) e (2,1) |
| R4 (bloco sup. esq.) | `x[1,1,4] ∨ x[1,2,4] ∨ x[2,1,4] ∨ x[2,2,4]` | o bloco não tem 4 |
| R2 (linha 2) | `¬x[2,1,3] ∨ ¬x[2,4,3]` | 3 repetido em (2,1) e (2,4) |
| R2 (linha 2) | `x[2,1,4] ∨ x[2,2,4] ∨ x[2,3,4] ∨ x[2,4,4]` | a linha 2 não tem 4 |
| R2 (linha 3) | `¬x[3,1,4] ∨ ¬x[3,4,4]` | 4 repetido em (3,1) e (3,4) |
| R2 (linha 3) | `x[3,1,3] ∨ x[3,2,3] ∨ x[3,3,3] ∨ x[3,4,3]` | a linha 3 não tem 3 |
| R4 (bloco inf. esq.) | `¬x[3,1,4] ∨ ¬x[4,2,4]` | 4 repetido em (3,1) e (4,2) |
| R4 (bloco inf. esq.) | `x[3,1,3] ∨ x[3,2,3] ∨ x[4,1,3] ∨ x[4,2,3]` | o bloco não tem 3 |

A pista (2,1)=3 aparece em 4 das 8 cláusulas violadas, mais que qualquer outra
pista, e o `degree` a remove. Sem ela, o 3 da linha 1 pode ficar em (1,2) e o
LTN converge. Foi 1 reparo, o ótimo (remover (4,3) também serviria).

**Convergência do LTN** (violações a cada checagem):

```
It. 1  iter 10    █████████████████████████████████████ 37
       iter 260   ████████ 8
       iter 2000  ████████ 8   não converge (parado desde a iter 260)
It. 2  iter 10    ███████████████████████████████████████ 39
       iter 50    ███████████████████████████ 27
       iter 90    ██████████████ 14
       iter 190   ██████ 6
       iter 200   ✓ 0   converge
```

### Caso 2 — LBM + MaxSAT(greedy), tabuleiro 20 (difícil, sem solução)

**Por que não tem solução.** A coluna 3 precisa de um 2. As linhas 3 e 4 dessa
coluna já têm as pistas 3 e 4. Sobram (1,3) e (2,3), mas as duas ficam no bloco
superior direito, que já tem o 2 da pista (1,4). R3 e R4 não podem ser satisfeitas
ao mesmo tempo.

```
Tabuleiro 20               Onde o 2 da coluna 3 poderia ir

 .   .  │  .  [2]           .   .  │  ×  [2]
[1]  .  │  .   .           [1]  .  │  ×   .
────────┼─────────         ────────┼─────────
 .   .  │ [3]  .            .   .  │ [3]  .
 .   .  │ [4]  .            .   .  │ [4]  .

```

**Iterações do MaxSAT:**

```
Iteração 1 (4 pistas)      Iteração 2 (3 pistas)

 3   4  │  1  [2]*          2   3  │  1  (4)
[1]  2  │  4*  3           [1]  4  │  2   3
────────┼─────────         ────────┼─────────
 4   1  │ [3]  2*           4   1  │ [3]  2
 2   3  │ [4]* 1            3   2  │ [4]  1

4 violações (R3: 4)        0 violações ✓
greedy remove (1,4)=2      FIM = solução final
                           (1 reparo, ótimo)
```

**Cláusulas violadas na iteração 1.** As linhas e os blocos estão todos certos; só a
regra das colunas quebra:

| Regra | Cláusula violada | Por quê |
|---|---|---|
| R3 (coluna 3) | `x[1,3,2] ∨ x[2,3,2] ∨ x[3,3,2] ∨ x[4,3,2]` | a coluna 3 não tem 2 |
| R3 (coluna 3) | `¬x[2,3,4] ∨ ¬x[4,3,4]` | 4 repetido em (2,3) e (4,3) |
| R3 (coluna 4) | `¬x[1,4,2] ∨ ¬x[3,4,2]` | 2 repetido em (1,4) e (3,4) |
| R3 (coluna 4) | `x[1,4,4] ∨ x[2,4,4] ∨ x[3,4,4] ∨ x[4,4,4]` | a coluna 4 não tem 4 |

O LBM "empurra" para a coluna 4 o 2 que faltaria na coluna 3. O erro aparece
exatamente onde está a contradição. Sem a pista (1,4), o 2 da coluna 3 vai para
(2,3), a célula que antes estava bloqueada.

**Energia do LBM** (█ = 1 cláusula violada = 10 de energia):

```
It. 1  passo 0      ████████████████████████████████████ 36   E = 360
       passo 2 500  ████ 4   E = 40
       passo 20 000 ████ 4   E = 40, parada (3 cadeias, 60 000 passos)
It. 2  passo 0      ████████████████████████████████████████████ 44   E = 440 (2ª cadeia; a 1ª congelou sem chegar a 0)
       passo 223    ✓ 0   E = 0
```

### Caso 3 — LBM + MaxSAT(random), tabuleiro 24 (difícil, sem solução)

**Por que não tem solução.** A célula (3,2) não tem nenhum candidato:

- não pode ser 4 nem 1, porque a linha 3 já tem as pistas 4 em (3,1) e 1 em (3,3);
- não pode ser 3 nem 2, porque a coluna 2 já tem as pistas 3 em (2,2) e 2 em (4,2).

```
Tabuleiro 24               A célula (3,2) não tem candidato

 .   .  │  .   .            .   .  │  .   .
 .  [3] │  .   .            .  [3] │  .   .
────────┼─────────         ────────┼─────────
[4]  .  │ [1]  .           [4]  ×  │ [1]  .
 .  [2] │  .   .            .  [2] │  .   .

```

**Iterações do MaxSAT:**

```
Iteração 1 (4 pistas)      Iteração 2 (3 pistas)

 1   4  │  2   3            2   4  │  3   1
 2  [3] │  4   1            1  [3] │  4   2
────────┼─────────         ────────┼─────────
[4]  1* │ [1]* 2           [4]  1  │ (2)  3
 3* [2] │  3*  4            3  [2] │  1   4

4 violações (R2: 4)        0 violações ✓
random remove (3,3)=1      FIM = solução final
                           (1 reparo, ótimo)
```

**Cláusulas violadas na iteração 1.** O LBM coloca 1 em (3,2). Isso repete o 1 na
linha 3 e, em cadeia, repete o 3 na linha 4. Colunas e blocos ficam certos:

| Regra | Cláusula violada | Por quê |
|---|---|---|
| R2 (linha 3) | `¬x[3,2,1] ∨ ¬x[3,3,1]` | 1 repetido em (3,2) e (3,3) |
| R2 (linha 3) | `x[3,1,3] ∨ x[3,2,3] ∨ x[3,3,3] ∨ x[3,4,3]` | a linha 3 não tem 3 |
| R2 (linha 4) | `x[4,1,1] ∨ x[4,2,1] ∨ x[4,3,1] ∨ x[4,4,1]` | a linha 4 não tem 1 |
| R2 (linha 4) | `¬x[4,1,3] ∨ ¬x[4,3,3]` | 3 repetido em (4,1) e (4,3) |

A heurística aleatória sorteia (3,3)=1. Isso libera o 1 para a célula (3,2), e o
LBM resolve em 173 passos.

**Energia do LBM:**

```
It. 1  passo 0      ██████████████████████████████████████ 38   E = 380
       passo 2 500  ████ 4   E = 40
       passo 20 000 ████ 4   E = 40, parada (3 cadeias, 60 000 passos)
It. 2  passo 0      ████████████████████████████████████████████ 44   E = 440
       passo 173    ✓ 0   E = 0
```

### Caso 4 — LTN + MaxSAT(greedy), tabuleiro 3 (fácil, solução única): uma limitação

Aqui o tabuleiro **tem solução**. A falha é do LTN, não do tabuleiro.

```
Tabuleiro 3                Solução (força bruta)      Proposta do LTN (it. 1)

[4] [1] │  .   .           [4] [1] │  2   3           [4] [1] │  3*  2*
[3]  .  │  .  [4]          [3]  2  │  1  [4]          [3]  2  │  1  [4]
────────┼─────────         ────────┼─────────         ────────┼─────────
 .  [4] │  .   .            2  [4] │  3   1            2  [4] │  3*  1
[1]  .  │  .   .           [1]  3  │  4   2           [1]  3  │  4   2*

                                                      (1,3) e (1,4) trocados
```

**Cláusulas violadas na iteração 1.** A proposta é a solução certa com o 2 e o 3 da
linha 1 trocados. Linhas e blocos continuam perfeitos; só as colunas 3 e 4 quebram:

| Regra | Cláusula violada | Por quê |
|---|---|---|
| R3 (coluna 3) | `x[1,3,2] ∨ x[2,3,2] ∨ x[3,3,2] ∨ x[4,3,2]` | a coluna 3 não tem 2 |
| R3 (coluna 3) | `¬x[1,3,3] ∨ ¬x[3,3,3]` | 3 repetido em (1,3) e (3,3) |
| R3 (coluna 4) | `¬x[1,4,2] ∨ ¬x[4,4,2]` | 2 repetido em (1,4) e (4,4) |
| R3 (coluna 4) | `x[1,4,3] ∨ x[2,4,3] ∨ x[3,4,3] ∨ x[4,4,3]` | a coluna 4 não tem 3 |

Para corrigir, o LTN teria de trocar as duas células **ao mesmo tempo**. Mexer em
só uma repete um número na linha 1 e aumenta a perda, e o gradiente não atravessa
esse "morro". O grau de verdade mostra isso: R3 para, enquanto as outras sobem,
e nem 2000 iterações mudam o quadro.

| Grau de verdade | iter 260 | iter 510 | iter 2000 |
|---|---|---|---|
| R1 | 0,826 | 0,899 | 0,930 |
| R2 | 0,823 | 0,899 | 0,930 |
| **R3** | **0,812** | **0,820** | **0,826** ← parado |
| R4 | 0,827 | 0,900 | 0,930 |

O MaxSAT não sabe que o tabuleiro tinha solução. Ele trata a falha como contradição
e passa a remover pistas **corretas**:

```
Iteração 1 (6 pistas)      Iteração 2 (5 pistas)      Iteração 3 (4 pistas)

[4] [1] │  3*  2*          [4] [1] │  3   2           [4] [1] │  3   2
[3]  2  │  1  [4]          [3]  2  │  1* (4)*         [3]  2  │  4  (1)
────────┼─────────         ────────┼─────────         ────────┼─────────
 2  [4] │  3*  1            2  [4] │  1*  3            2  [4] │  1   3
[1]  3  │  4   2*          [1]  3  │  4*  4*          (1)  3  │  2   4

4 violações (R3: 4)        8 violações                0 violações ✓
greedy remove (2,4)=4      R2: 2 · R3: 4 · R4: 2      FIM = solução final
                           greedy remove (4,1)=1      (2 reparos)
```

```
Final × solução correta
(! = célula diferente)

[4] [1] │  3!  2!
[3]  2  │  4! (1)!
────────┼─────────
 2  [4] │  1!  3!
(1)  3  │  2!  4!

8 das 16 células diferem
```

Na iteração 2, depois de perder a pista (2,4), o LTN piora: a linha 4 fica com
dois 4s e sem 2, e as colunas 3 e 4 continuam erradas. Agora quem para é R1, com
grau 0,827 contra 0,93 das outras regras. Só depois de remover também (4,1) o
LTN converge. A grade final é válida para R1–R4, mas **não é a solução do
tabuleiro original**: 8 das 16 células são diferentes. É o fenômeno discutido na
pergunta 9.

**Convergência do LTN:**

```
It. 1  iter 10    ████████████████████ 20
       iter 260   ████ 4
       iter 2000  ████ 4   parado (R3 = 0,826)
It. 2  iter 10    █████████████████████████████████████████ 41
       iter 260   ████████ 8
       iter 2000  ████████ 8   parado (R1 = 0,827)
It. 3  iter 10    ██████████████████████████ 26
       iter 130   ██████████████████ 18
       iter 250   ██████ 6
       iter 300   ✓ 0   converge
```

### Caso extra — o LBM gerando soluções a partir do tabuleiro vazio

Sem nenhuma pista, cada semente leva a uma grade válida diferente, todas com energia
zero: são amostras distintas da mesma distribuição p(x) ∝ exp(−E(x)/τ). Na
semente 1, as duas primeiras cadeias congelaram antes de chegar a zero, e a
terceira achou a grade em 444 passos.

```
Semente 0 (535 passos)     Semente 1 (40 444 passos)  Semente 2 (244 passos)

 3   4  │  1   2            2   1  │  3   4            4   3  │  2   1
 1   2  │  3   4            4   3  │  1   2            1   2  │  3   4
────────┼─────────         ────────┼─────────         ────────┼─────────
 2   1  │  4   3            3   2  │  4   1            3   1  │  4   2
 4   3  │  2   1            1   4  │  2   3            2   4  │  1   3

E = 0 ✓                    E = 0 ✓                    E = 0 ✓
```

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
