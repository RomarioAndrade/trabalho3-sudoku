"""Tabelas do relatório a partir de results/results.csv.

Uso:
    python -m sudoku.compare --results results/results.csv --out results/comparacao.md

Gera (em Markdown):
  - Seção 2: resultados por dificuldade e comparação das heurísticas do MaxSAT;
  - Seção 3.1: as 5 perguntas da comparação par a par LTN x LBM
    (mesma semente), conforme o enunciado.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import pandas as pd
from .generate_benchmark import all_solutions

LEVELS = ["easy", "medium", "hard"]
LEVEL_PT = {"easy": "fácil", "medium": "médio", "hard": "difícil"}
LEVEL_PL = {"easy": "fáceis", "medium": "médios", "hard": "difíceis"}
RULES = ["R1", "R2", "R3", "R4"]


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |",
             "|" + "|".join("---" for _ in cols) + "|"]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(v) for v in row.values) + " |")
    return "\n".join(lines)


def board_str(b) -> str:
    return " / ".join("".join(str(v) if v else "." for v in row) for row in b)


def cells_diff(a, b) -> int:
    return sum(1 for r in range(4) for c in range(4) if a[r][c] != b[r][c])


def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, keep_default_na=False)
    df["heuristic"] = df["heuristic"].astype(str)
    df["solved"] = df["solved"].astype(str).str.lower().eq("true")
    df["final"] = df["final_board"].apply(json.loads)
    df["initial"] = df["initial_board"].apply(json.loads)
    # resolvido E sem trocar nenhuma pista original (o MaxSAT pode relaxar pistas)
    df["keeps_clues"] = [all(f[r][c] == b[r][c] for r in range(4) for c in range(4) if b[r][c])
                         for f, b in zip(df["final"], df["initial"])]
    df["solved_strict"] = df["solved"] & df["keeps_clues"]
    return df


def label(method, heuristic):
    return f"{method.upper().replace('+MAXSAT', ' + MaxSAT')}" + \
        (f"({heuristic})" if heuristic else "")


# ---------------------------------------------------------------------------
# Seção 2
# ---------------------------------------------------------------------------
def section2(df: pd.DataFrame) -> str:
    out = ["## Seção 2 — Resultados\n",
           "Cada tabuleiro foi executado com 3 sementes (0, 1, 2); cada linha "
           "agrega 10 tabuleiros x 3 sementes = 30 execuções. "
           "'Resolvidos' = execuções cuja solução final não viola R1–R4. "
           "'Respeitando as pistas' = resolvidos sem alterar nenhuma pista original "
           "(o MaxSAT pode relaxar pistas; num tabuleiro inconsistente isso é "
           "inevitável, num consistente significa que uma pista correta foi descartada).\n"]
    configs = [("ltn", ""), ("lbm", ""),
               ("ltn+maxsat", "degree"), ("lbm+maxsat", "degree")]
    for lvl in LEVELS:
        rows = []
        for (m, h) in configs:
            d = df[(df.method == m) & (df.heuristic == h) & (df.difficulty == lvl)]
            rows.append({"Método": label(m, h),
                         "Resolvidos": f"{d.solved.sum()}/{len(d)}",
                         "Respeitando as pistas": f"{d.solved_strict.sum()}/{len(d)}",
                         "Tempo médio (s)": f"{d.time.mean():.2f}",
                         "Violações residuais (média)": f"{d.n_viol.mean():.2f}",
                         "Reparos (média)": f"{d.n_repairs.mean():.2f}"})
        out.append(f"### Tabuleiros {LEVEL_PL[lvl]} (10)\n")
        out.append(md_table(pd.DataFrame(rows)) + "\n")

    out.append("### Heurísticas do MaxSAT\n")
    rows = []
    for base in ("ltn+maxsat", "lbm+maxsat"):
        for h in ("degree", "random", "greedy"):
            d = df[(df.method == base) & (df.heuristic == h)]
            need = d[d.n_repairs > 0]
            rows.append({"Solver": base.split("+")[0].upper(), "Heurística": h,
                         "Resolvidos": f"{d.solved.sum()}/{len(d)}",
                         "Respeitando as pistas": f"{d.solved_strict.sum()}/{len(d)}",
                         "Nº médio de reparos": f"{d.n_repairs.mean():.2f}",
                         "Reparos (só onde houve reparo)": f"{need.n_repairs.mean():.2f}" if len(need) else "-",
                         "Iterações do laço (média)": f"{d.iters.mean():.2f}",
                         "Tempo médio (s)": f"{d.time.mean():.2f}"})
    out.append(md_table(pd.DataFrame(rows)) + "\n")

    out.append("### Heurísticas nos tabuleiros inconsistentes (0 soluções)\n")
    incons = df[df.n_solutions == 0]
    rows = []
    for base in ("ltn+maxsat", "lbm+maxsat"):
        for h in ("degree", "random", "greedy"):
            d = incons[(incons.method == base) & (incons.heuristic == h)]
            rows.append({"Solver": base.split("+")[0].upper(), "Heurística": h,
                         "Resolvidos": f"{d.solved.sum()}/{len(d)}",
                         "Nº médio de reparos": f"{d.n_repairs.mean():.2f}",
                         "Tempo médio (s)": f"{d.time.mean():.2f}"})
    out.append(md_table(pd.DataFrame(rows)) + "\n")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Seção 3.1 — comparação par a par LTN x LBM
# ---------------------------------------------------------------------------
def section31(df: pd.DataFrame) -> str:
    ltn = df[df.method == "ltn"].set_index(["board_idx", "seed"])
    lbm = df[df.method == "lbm"].set_index(["board_idx", "seed"])
    pair = ltn.add_suffix("_ltn").join(lbm.add_suffix("_lbm"), how="inner")
    out = ["## Seção 3.1 — Comparação direta LTN x LBM\n",
           "LTN e LBM foram executados com a **mesma semente** em cada tabuleiro. "
           "As tabelas abaixo usam os pares (tabuleiro, semente).\n"]

    # Q1 — solução idêntica? (semente 0)
    out.append("### 1. Solução idêntica? (semente 0)\n")
    rows = []
    s0 = pair.xs(0, level="seed")
    for idx, r in s0.iterrows():
        rows.append({"Tabuleiro": idx, "Dificuldade": r.difficulty_ltn,
                     "Pistas": board_str(r.initial_ltn),
                     "Nº soluções": r.n_solutions_ltn,
                     "LTN": "ok" if r.solved_ltn else "falhou",
                     "LBM": "ok" if r.solved_lbm else "falhou",
                     "Células diferentes": cells_diff(r.final_ltn, r.final_lbm)})
    t = pd.DataFrame(rows)
    out.append(md_table(t) + "\n")
    both = t[(t.LTN == "ok") & (t.LBM == "ok")]
    ident = (both["Células diferentes"] == 0).sum()
    out.append(f"- Pares em que ambos resolveram: {len(both)}; soluções idênticas: "
               f"{ident}; diferentes: {len(both) - ident} "
               f"(todas as diferenças ocorrem em tabuleiros com mais de uma solução: "
               f"{bool((both[both['Células diferentes'] > 0]['Nº soluções'] > 1).all())}).")
    allp = pair.reset_index()
    allp["diff"] = [cells_diff(a, b) for a, b in zip(allp.final_ltn, allp.final_lbm)]
    out.append(f"- Considerando as 3 sementes ({len(allp)} pares): soluções idênticas em "
               f"{(allp['diff'] == 0).sum()} pares; média de "
               f"{allp['diff'].mean():.2f} células diferentes.\n")

    # Q2 — qual convergiu primeiro?
    out.append("### 2. Qual convergiu primeiro?\n")
    rows = []
    for lvl in LEVELS + ["todos"]:
        d = allp if lvl == "todos" else allp[allp.difficulty_ltn == lvl]
        bs = d[d.solved_ltn & d.solved_lbm]
        rows.append({"Dificuldade": LEVEL_PT.get(lvl, lvl),
                     "Tempo médio LTN (s)": f"{d.time_ltn.mean():.2f}",
                     "Tempo médio LBM (s)": f"{d.time_lbm.mean():.2f}",
                     "Só pares resolvidos: LTN (s)": f"{bs.time_ltn.mean():.2f}" if len(bs) else "-",
                     "Só pares resolvidos: LBM (s)": f"{bs.time_lbm.mean():.2f}" if len(bs) else "-",
                     "LBM mais rápido em": f"{(d.time_lbm < d.time_ltn).sum()}/{len(d)}"})
    out.append(md_table(pd.DataFrame(rows)) + "\n")

    # Q3 — estabilidade
    out.append("### 3. Estabilidade (3 sementes)\n")
    rows = []
    for m in ("ltn", "lbm"):
        d = df[df.method == m]
        g = d.groupby("board_idx")
        distinct = g["final_board"].nunique()
        solved_var = g["solved"].nunique()
        rows.append({"Método": m.upper(),
                     "Tabuleiros com solução diferente entre sementes":
                         f"{(distinct > 1).sum()}/{len(distinct)}",
                     "Tabuleiros em que sucesso/falha muda com a semente":
                         f"{(solved_var > 1).sum()}/{len(solved_var)}",
                     "Variância média do tempo (s²)": f"{g['time'].var().mean():.3f}",
                     "Variância média das violações residuais": f"{g['n_viol'].var().mean():.3f}"})
    out.append(md_table(pd.DataFrame(rows)) + "\n")
    rows = []
    for m in ("ltn", "lbm"):
        for lvl in LEVELS:
            d = df[(df.method == m) & (df.difficulty == lvl)]
            g = d.groupby("board_idx")
            rows.append({"Método": m.upper(), "Dificuldade": LEVEL_PT[lvl],
                         "Var. tempo (s²)": f"{g['time'].var().mean():.3f}",
                         "Var. violações": f"{g['n_viol'].var().mean():.3f}",
                         "Soluções distintas (média por tabuleiro)":
                             f"{g['final_board'].nunique().mean():.2f}"})
    out.append(md_table(pd.DataFrame(rows)) + "\n")

    # Q4 — qualidade / matriz de concordância
    out.append("### 4. Qualidade e matriz de concordância (todos os pares)\n")
    a = allp
    m = pd.DataFrame({
        "": ["LTN resolveu", "LTN falhou"],
        "LBM resolveu": [int((a.solved_ltn & a.solved_lbm).sum()),
                         int((~a.solved_ltn & a.solved_lbm).sum())],
        "LBM falhou": [int((a.solved_ltn & ~a.solved_lbm).sum()),
                       int((~a.solved_ltn & ~a.solved_lbm).sum())]})
    out.append(md_table(m) + "\n")
    for lvl in LEVELS:
        d = a[a.difficulty_ltn == lvl]
        out.append(f"- {LEVEL_PT[lvl]}: ambos resolvem {int((d.solved_ltn & d.solved_lbm).sum())}, "
                   f"só LTN {int((d.solved_ltn & ~d.solved_lbm).sum())}, "
                   f"só LBM {int((~d.solved_ltn & d.solved_lbm).sum())}, "
                   f"ambos falham {int((~d.solved_ltn & ~d.solved_lbm).sum())} (de {len(d)})")
    incons = a[a.n_solutions_ltn == 0]
    out.append(f"- Nos tabuleiros inconsistentes ({incons.index.size} pares) ambos falham "
               f"em {int((~incons.solved_ltn & ~incons.solved_lbm).sum())}.")
    bs = a[a.solved_ltn & a.solved_lbm]
    out.append(f"- Quando ambos resolvem ({len(bs)} pares), as duas soluções têm 0 violações "
               f"de R1–R4 e respeitam todas as pistas: são igualmente válidas.\n")

    # Q5 — padrão de erro
    out.append("### 5. Padrão de erro (violações por regra nas execuções que falharam)\n")
    rows = []
    for mth in ("ltn", "lbm"):
        for scope, d in (("todas as falhas", df[(df.method == mth) & ~df.solved]),
                         ("falhas em tabuleiros com solução",
                          df[(df.method == mth) & ~df.solved & (df.n_solutions > 0)])):
            tot = d[[f"viol_{r}" for r in RULES]].sum()
            s = tot.sum()
            rows.append({"Método": mth.upper(), "Escopo": scope, "Falhas": len(d),
                         **{r: f"{int(tot[f'viol_{r}'])} ({100 * tot[f'viol_{r}'] / s:.0f}%)"
                            if s else "0" for r in RULES}})
    out.append(md_table(pd.DataFrame(rows)) + "\n")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=Path("results/results.csv"))
    ap.add_argument("--out", type=Path, default=Path("results/comparacao.md"))
    args = ap.parse_args()
    df = load(args.results)
    nsol = {i: len(all_solutions(b)) for i, b in
            df.groupby("board_idx")["initial"].first().items()}
    df["n_solutions"] = df.board_idx.map(nsol)
    text = "# Resultados gerados automaticamente\n\n" + section2(df) + "\n" + section31(df)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
