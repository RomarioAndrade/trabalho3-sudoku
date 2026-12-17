# Trabalho 3 — Raciocínio em NeSy AI: Sudoku 4x4 com LTN, LBM e MaxSAT

**Disciplina:** Inteligência Artificial Neuro-Simbólica
**Professor:** Edjard Mota — ICOMP/UFAM
**Prazo:** 17 de dezembro de 2026

**Equipe:** Romário Andrade, Gabriel Rodrigues e Joshua Tadeu

Implementação e comparação de três formas de raciocinar sobre as regras do
Sudoku 4x4 — LTN (gradiente), LBM (amostragem) e reparo MaxSAT —, com
experimentos em 30 tabuleiros e análise crítica em [`docs/ANALISE.md`](docs/ANALISE.md).

---

## O que é este trabalho

O material da disciplina apresenta o Sudoku como exemplo de raciocínio em
NeSy AI (slides 7–15), mostra que RBM é um modelo generativo (slide 16) e
que LBM estende RBM com restrições lógicas (slides 18–19).

Você deve implementar e comparar **três formas de raciocinar** sobre a
mesma base de conhecimento (as regras do Sudoku):

1. **LTN** — raciocínio por diferenciação (gradiente).
2. **LBM** — raciocínio por amostragem (SA). Como LBM estende um RBM
   (modelo generativo), ele gera soluções.
3. **MaxSAT repair** — raciocínio simbólico sobre a KB: quando LTN ou
   LBM ficam presos, o MaxSAT identifica quais pistas relaxar e
   re-invoca o solver.

---

## Escopo

- Sudoku 4x4 (16 células, 4 blocos 2x2, valores 1–4).
- 64 variáveis proposicionais x[r,c,k].
- KB com 448 cláusulas base (+ uma unitária por célula pré-preenchida).

---

## Instalação

Requer Python 3.10+.

```bash
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

No Windows, o comando de ativação é:

```bash
.venv\Scripts\activate
```

---

## Verificação rápida da instalação

Com o ambiente virtual ativo, execute:

```bash
python -c "from sudoku.kb import build_kb; print(len(build_kb([[0]*4]*4)))"
python -c "import ltn; print(hasattr(ltn, 'Quantifier'))"
```

A primeira linha deve imprimir **448** (cláusulas R1–R4) e a segunda **True**
(confirma que o pacote `ltn` instalado é o **LTNtorch**).

> **Atenção — pacote do LTN.** O `requirements.txt` original pedia `ltn>=2.0`,
> que é a versão **TensorFlow** do LTN e não tem a API usada pelo template.
> Este repositório usa o **LTNtorch** (`pip install LTNtorch`, importado como
> `ltn`). Se você já tinha o pacote antigo instalado, remova-o antes:
> `pip uninstall -y ltn tensorflow && pip install LTNtorch`.

---

## Estrutura do repositório

```
trabalho3-sudoku/
├── README.md                        ← este arquivo (instruções e resultados)
├── relatorio.pdf                    ← relatório no formato SBC (5 páginas)
├── requirements.txt
├── .gitignore
├── docs/
│   ├── teoria.md                    ← leitura obrigatória
│   ├── neurosymbolic_resumo.md      ← resumo de NeSy AI
│   └── ANALISE.md                   ← análise crítica e rastros de resolução
├── sudoku/
│   ├── __init__.py
│   ├── kb.py                        ← cláusulas R1–R5 (448 + nº de pistas)
│   ├── ltn_solver.py                ← solucionador LTN (LTNtorch + Adam)
│   ├── lbm_solver.py                ← solucionador LBM (energia + simulated annealing)
│   ├── maxsat_repair.py             ← laço MaxSAT com heurísticas degree/random/greedy
│   ├── experiments.py               ← roda todos os métodos no benchmark
│   ├── generate_benchmark.py        ← gera os 30 tabuleiros (10 por dificuldade)
│   ├── compare.py                   ← tabelas do relatório (seção 2 e 3.1)
│   └── traces.py                    ← rastros completos de resolução (seção 4)
├── data/
│   ├── sample_boards.csv            ← 6 tabuleiros de exemplo (template)
│   └── benchmark.csv                ← benchmark de 30 tabuleiros
├── results/
│   ├── results.csv                  ← uma linha por (tabuleiro × método × heurística × semente)
│   ├── comparacao.md                ← tabelas geradas por compare.py
│   └── traces.md                    ← rastros gerados por traces.py
└── relatorio/
    ├── relatorio.tex                ← fonte LaTeX do relatorio.pdf
    ├── sbc-template.sty             ← estilo oficial da SBC
    └── *.dat                        ← dados da Figura 1
```

Para recompilar o relatório: `cd relatorio && pdflatex relatorio.tex && pdflatex relatorio.tex`
e copiar o `relatorio.pdf` gerado para a raiz. Também é possível subir a pasta
`relatorio/` como projeto no Overleaf.

---

## Validação cruzada com SAT solver (opcional, recomendado)

A função `write_cnf` em `sudoku/kb.py` exporta sua KB para o formato
DIMACS CNF, que qualquer SAT solver entende. Isso serve para **validar
sua KB de forma independente** do `_grader.py`: se o Minisat disser
`SATISFIABLE`, sua KB está correta.

### Como rodar

**Passo 1 — Gerar o arquivo `.cnf` a partir do seu tabuleiro**

Abra o terminal na raiz do projeto e execute:

```bash
python3 -c "
from sudoku.kb import build_kb, write_cnf
board = [[1,0,0,0],[0,0,4,0],[0,3,0,0],[0,0,0,2]]
kb = build_kb(board)
write_cnf(kb, 'sudoku.cnf')
print(f'KB gerada com {len(kb)} cláusulas')
"
```

Isso cria o arquivo `sudoku.cnf` na raiz do projeto.

**Passo 2 — Instalar um SAT solver (uma vez só)**

No macOS (via Homebrew):

```bash
brew install minisat
```

No Linux (Ubuntu/Debian):

```bash
sudo apt install minisat
```

Alternativa em Python (funciona em qualquer sistema):

```bash
pip install python-sat
```

**Passo 3 — Rodar o solver no arquivo `.cnf`**

Com Minisat:

```bash
minisat sudoku.cnf resultado.txt
```

Saída esperada:

```
SATISFIABLE
```

Ou, se usar `python-sat`:

```bash
python3 -c "
from pysat.solvers import Minisat22
with open('sudoku.cnf') as f:
    lines = [l for l in f if not l.startswith('p') and not l.startswith('c')]
with Minisat22(bootstrap_with=[[int(x) for x in l.split()[:-1]] for l in lines]) as s:
    print('SATISFIABLE' if s.solve() else 'UNSATISFIABLE')
"
```

### Interpretando o resultado

| Resposta | Significado |
|---|---|
| `SATISFIABLE` | Sua KB está correta e o tabuleiro tem solução |
| `UNSATISFIABLE` | Sua KB tem erro (regra mal codificada) OU o tabuleiro é inconsistente |

Se o `_grader.py` disser OK mas o Minisat disser `UNSATISFIABLE`,
há um bug na sua KB.

### Onde encaixar no seu código

Se quiser integrar no `experiments.py`, adicione ao final de `run_one`:

```python
from sudoku.kb import write_cnf
write_cnf(build_kb(board), f"sudoku_{board_idx}.cnf")
```

Isso salva um `.cnf` por instância, útil para debug.

---

## Como rodar os experimentos

Execute a partir da raiz do projeto, com o ambiente virtual ativo:

```bash
# 1. (opcional) regenerar o benchmark — semente fixa, sai sempre igual
python -m sudoku.generate_benchmark --out data/benchmark.csv

# 2. rodar tudo: ltn, lbm, ltn+maxsat e lbm+maxsat x {degree, random, greedy}
#    x sementes {0, 1, 2} = 720 execuções, em paralelo (~45 min em 8 núcleos)
python -m sudoku.experiments --benchmark data/benchmark.csv --out results/results.csv

# 3. tabelas do relatório (seção 2 e comparação par a par da seção 3.1)
python -m sudoku.compare --results results/results.csv --out results/comparacao.md

# 4. rastros completos de resolução (seção 4 do ANALISE.md)
python -m sudoku.traces --benchmark data/benchmark.csv --out results/traces.md
```

Opções úteis do `experiments.py`: `--methods`, `--heuristics`, `--seeds`,
`--workers` (padrão: nº de núcleos).

**Benchmark** (`data/benchmark.csv`): os 6 tabuleiros do template mais 24
gerados com semente fixa.

| Dificuldade | Critério | Observação |
|---|---|---|
| fácil | 6 pistas, solução única | |
| médio | 4 pistas, solução única | inclui 1 tabuleiro inconsistente vindo do template |
| difícil | 4 pistas | 5 inconsistentes (0 soluções, exigem MaxSAT) e 5 com 2–6 soluções |

---

## Resultados

30 tabuleiros × 3 sementes (0, 1, 2) = 30 execuções por célula da tabela.
**Resolvidos** = solução final sem violações de R1–R4. **Respeitando as
pistas** = resolvidos sem alterar nenhuma pista original (o MaxSAT pode
relaxar pistas; em tabuleiro inconsistente isso é inevitável).
MaxSAT com a heurística `degree`. Tabelas completas em
[`results/comparacao.md`](results/comparacao.md) e rastros em
[`results/traces.md`](results/traces.md).

| Método | Fácil: resolvidos | Fácil: tempo (s) | Médio: resolvidos | Médio: tempo (s) | Difícil: resolvidos | Difícil: tempo (s) |
|---|---|---|---|---|---|---|
| LTN | 25/30 | 25.01 | 20/30 | 35.12 | 14/30 | 54.98 |
| LBM | 23/30 | 4.49 | 10/30 | 7.12 | 14/30 | 6.42 |
| LTN + MaxSAT | 30/30 (26 respeitando as pistas) | 35.56 | 30/30 (22) | 73.81 | 30/30 (14) | 74.20 |
| LBM + MaxSAT | 30/30 (24) | 5.71 | 30/30 (13) | 13.33 | 30/30 (15) | 9.59 |

Os tabuleiros inconsistentes (1 médio e 5 difíceis) não têm solução: nenhum
solver puro os resolve, e o MaxSAT os resolve relaxando pistas.

O `timeout` de 120 s do template não interrompe o solver; as execuções que
passam dele são marcadas na coluna `timed_out` do `results.csv`. Isso aconteceu
em 41 das 720 execuções, todas com LTN (39 delas no LTN + MaxSAT, que chega a
chamar o LTN várias vezes com até 2000 iterações cada).

**Heurísticas do MaxSAT** (90 execuções cada):

| Solver | Heurística | Respeitando as pistas | Reparos (média) | Tempo médio (s) |
|---|---|---|---|---|
| LTN | degree | 62/90 | 0.53 | 61.19 |
| LTN | random | 61/90 | 0.47 | 53.26 |
| LTN | greedy | 62/90 | 0.53 | 60.49 |
| LBM | degree | 52/90 | 0.71 | 9.55 |
| LBM | random | 49/90 | 0.76 | 9.75 |
| LBM | greedy | 52/90 | 0.71 | 9.82 |

### Decisões de implementação

- **Parâmetros:** todas as funções mantêm os nomes, parâmetros e valores padrão
  do template, e os experimentos usam esses valores: LTN com `lr = 0.01` e até
  `max_iter = 2000`; LBM com τ de 5 a 0.05, até 3 cadeias de 20 000 passos e
  λ = 10; MaxSAT com até `max_iter = 10` iterações e `k_reset = 1`.
- **LTN:** LTNtorch; `Exists` por soma probabilística `1 − ∏(1 − x)` em vez do
  pMean padrão (com pMean o treino estagna em sat ≈ 0.47 sem escolher um número
  por célula); inicialização aleatória N(0, 0.1) por semente; Adam. Critério de
  parada: a cada 10 iterações o tabuleiro discretizado (argmax) é checado contra
  R1–R4, e o treino para quando não há violações ou ao chegar a `max_iter`.
  As execuções que convergiram usaram em média 194 iterações (máximo 440).
- **LBM:** energia `E = λ Σ φᵢ` (λ = 10) e simulated annealing com
  Metropolis-Hastings, τ de 5 a 0.05, até 3 cadeias de 20 000 passos. As pistas
  ficam presas (evidência observada) e, além do flip de um bit, há uma proposta
  de "mover célula" (trocar o one-hot inteiro); só com flips o SA resolvia
  ≤ 2/20 execuções.
- **MaxSAT:** R1–R4 hard, R5 soft. As candidatas a reset são as pistas que
  aparecem em cláusulas violadas (ou, se não houver, as pistas vizinhas das
  células em conflito).
