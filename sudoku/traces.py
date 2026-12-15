"""Rastros completos de resolução para o ANALISE.md (seção 4).

Uso:
    python -m sudoku.traces --benchmark data/benchmark.csv --out results/traces.md

Para cada caso mostra: tabuleiro inicial, trace do solver (LTN: sat/perda por
iteração; LBM: energia por passo), trace do MaxSAT (violações + células
resetadas por iteração) e solução final.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import torch
from .kb import build_kb
from .ltn_solver import solve as ltn_solve
from .lbm_solver import LogicalBoltzmannMachine
from .maxsat_repair import repair
from .experiments import load_benchmark, LTN_MAX_ITER
from .generate_benchmark import all_solutions

# (índice no benchmark, solver, heurística, descrição)
CASES = [
    (10, "ltn", "degree", "tabuleiro 'medium' do template, inconsistente (0 soluções)"),
    (20, "lbm", "greedy", "tabuleiro 'hard' do template, inconsistente (0 soluções)"),
    (24, "lbm", "random", "tabuleiro 'hard' gerado, inconsistente (0 soluções)"),
    (3, "ltn", "greedy", "tabuleiro 'easy' com solução única em que o LTN sozinho falha"),
]


def grid(b) -> str:
    lines = ["```"]
    for r, row in enumerate(b):
        if r == 2:
            lines.append("------+------")
        cells = [str(v) if v else "." for v in row]
        lines.append(f"{cells[0]} {cells[1]} | {cells[2]} {cells[3]}")
    lines.append("```")
    return "\n".join(lines)


def solver_trace_md(solver, trace, max_rows=8) -> str:
    if not trace:
        return "_(sem trace)_"
    step = max(1, len(trace) // max_rows)
    rows = trace[::step]
    if rows[-1] is not trace[-1]:
        rows.append(trace[-1])
    if solver == "ltn":
        out = ["| iter | perda | sat(R1..R4) | R1 | R2 | R3 | R4 | violações |",
               "|---|---|---|---|---|---|---|---|"]
        for t in rows:
            r = t["rules"]
            out.append(f"| {t['iter']} | {t['loss']:.3f} | {t['sat']:.3f} | {r[0]:.3f} | "
                       f"{r[1]:.3f} | {r[2]:.3f} | {r[3]:.3f} | {t['n_viol']} |")
    else:
        out = ["| passo SA | energia | cláusulas violadas |", "|---|---|---|"]
        for (s, e, v) in rows:
            out.append(f"| {s} | {e:.1f} | {v} |")
    return "\n".join(out)


def run_case(board, solver, heuristic, seed=0):
    if solver == "ltn":
        fn = lambda b, seed=seed: ltn_solve(b, max_iter=LTN_MAX_ITER, seed=seed)
    else:
        fn = lambda b, seed=seed: LogicalBoltzmannMachine(build_kb(b)).solve(b, seed=seed)
    return repair(board, fn, heuristic=heuristic, max_iter=6, seed=seed, verbose=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", type=Path, default=Path("data/benchmark.csv"))
    ap.add_argument("--out", type=Path, default=Path("results/traces.md"))
    args = ap.parse_args()
    torch.set_num_threads(1)
    bench = load_benchmark(args.benchmark)
    md = ["# Rastros de resolução (semente 0)\n"]

    for n, (idx, solver, heur, desc) in enumerate(CASES, 1):
        board = bench.loc[idx, "board"]
        res = run_case(board, solver, heur)
        sols = all_solutions(board)
        md.append(f"## Caso {n}: {solver.upper()} + MaxSAT({heur}) — {desc}\n")
        md.append(f"Tabuleiro {idx} do benchmark ({bench.loc[idx, 'difficulty']}), "
                  f"{sum(v != 0 for row in board for v in row)} pistas, "
                  f"{len(sols)} solução(ões) segundo força bruta.\n")
        md.append("**Tabuleiro inicial:**\n\n" + grid(board) + "\n")
        for h in res["history"]:
            md.append(f"### Iteração {h['iter']} do MaxSAT\n")
            md.append(f"Pistas usadas nesta iteração:\n\n{grid(h['clues'])}\n")
            md.append(f"Trace do {solver.upper()} ({h['solver_iters']} "
                      f"{'iterações' if solver == 'ltn' else 'passos de SA'}, "
                      f"{h['solver_time']:.2f}s):\n")
            md.append(solver_trace_md(solver, h["solver_trace"]) + "\n")
            md.append(f"Solução proposta:\n\n{grid(h['board'])}\n")
            vr = {k: v for k, v in h["viol_by_rule"].items() if v}
            md.append(f"- Violações de R1–R4: **{h['n_viol']}** {vr if vr else ''}")
            if h["reset_cells"]:
                cells = ", ".join(f"({r},{c})" for (r, c) in h["reset_cells"])
                md.append(f"- Heurística **{heur}** reseta a(s) pista(s): **{cells}**\n")
            else:
                md.append("- Nenhuma violação: FIM.\n" if h["n_viol"] == 0
                          else "- Limite de iterações atingido.\n")
        relaxed = ", ".join(f"({r},{c})={board[r - 1][c - 1]}" for (r, c) in res["relaxed"])
        md.append(f"**Resultado:** {'resolvido' if res['solved'] else 'não resolvido'} em "
                  f"{res['iters']} iteração(ões) do MaxSAT, {res['n_repairs']} reparo(s)"
                  f"{' — pistas relaxadas: ' + relaxed if relaxed else ''}; "
                  f"tempo total {res['time']:.2f}s.\n")
        md.append("**Solução final:**\n\n" + grid(res["board"]) + "\n")
        print(f"caso {n} ok", flush=True)

    # Bônus: o LBM gerando soluções a partir do tabuleiro vazio
    empty = [[0] * 4 for _ in range(4)]
    md.append("## Extra: o LBM gera soluções a partir do tabuleiro vazio\n")
    md.append("Sem nenhuma pista, cada semente amostra uma grade válida diferente da "
              "distribuição p(x) ∝ exp(−E(x)):\n")
    for s in range(3):
        r = LogicalBoltzmannMachine(build_kb(empty)).solve(empty, seed=s)
        md.append(f"Semente {s} ({r['iters']} passos, {r['n_viol']} violações):\n\n"
                  + grid(r["board"]) + "\n")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(md))
    print(f"escrito em {args.out}")


if __name__ == "__main__":
    main()
