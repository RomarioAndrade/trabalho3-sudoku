"""Experimentos do Trabalho 3.

Uso:
    python -m sudoku.experiments --benchmark data/benchmark.csv --out results/results.csv

Por padrão roda, para cada tabuleiro e cada semente (0, 1, 2):
    ltn, lbm                                  (solvers puros)
    ltn+maxsat e lbm+maxsat x {degree, random, greedy}
em paralelo (--workers). A comparação par a par LTN x LBM e as tabelas do
relatório são geradas depois por `python -m sudoku.compare`.
"""
from __future__ import annotations
import argparse, json, os, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import pandas as pd
from .kb import build_kb, N
from .ltn_solver import solve as solve_ltn
from .lbm_solver import LogicalBoltzmannMachine
from .maxsat_repair import repair, violations_by_rule

HARD = build_kb([[0] * N for _ in range(N)])      # R1–R4 (448 cláusulas)


def load_benchmark(path: Path) -> pd.DataFrame:
    """CSV com 16 inteiros + rótulo de dificuldade. Retorna DataFrame com as
    colunas 'board' (lista 4x4) e 'difficulty'."""
    rows = []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        parts = line.strip().split(",")
        vals = list(map(int, parts[:16]))
        rows.append({"board": [vals[i * N:(i + 1) * N] for i in range(N)],
                     "difficulty": parts[16].strip()})
    return pd.DataFrame(rows)


def _ltn_fn(seed):
    return lambda b, seed=seed: solve_ltn(b, seed=seed)   # padrões do template


def _lbm_fn(seed):
    return lambda b, seed=seed: LogicalBoltzmannMachine(build_kb(b)).solve(b, seed=seed)


def run_one(board, method, timeout=120.0, seed=0) -> dict:
    """Roda um método com a heurística padrão do MaxSAT (degree); ver `_run`."""
    return _run(board, method, timeout, seed, "degree")


def _run(board, method, timeout, seed, heuristic) -> dict:
    """Roda um método ('ltn'|'lbm'|'ltn+maxsat'|'lbm+maxsat').
    Retorna dict: method, heuristic, seed, solved, time, n_viol, iters,
    n_repairs, viol_R1..viol_R4, final_board (JSON) e trace (JSON).

    `timeout` não interrompe o solver (os limites são max_iter / n_steps);
    execuções que passam do tempo são marcadas com timed_out=True.
    """
    t0 = time.time()
    base = method.split("+")[0]
    fn = _ltn_fn(seed) if base == "ltn" else _lbm_fn(seed)
    if method.endswith("+maxsat"):
        res = repair(board, fn, heuristic=heuristic, seed=seed, verbose=False)
        final, iters, n_repairs = res["board"], res["iters"], res["n_repairs"]
        trace = [{k: e[k] for k in ("iter", "n_viol", "viol_by_rule",
                                    "reset_cells", "board")} for e in res["history"]]
    else:
        res = fn(board)
        final, iters, n_repairs = res["board"], res["iters"], 0
        trace = res["trace"] if base == "ltn" else \
            [{"step": s, "energy": float(e), "n_viol": int(v)} for (s, e, v) in res["trace"]]
        heuristic = ""
    elapsed = time.time() - t0
    by_rule = violations_by_rule(final, HARD)
    n_viol = sum(by_rule.values())
    return {"method": method, "heuristic": heuristic, "seed": seed,
            "solved": n_viol == 0, "time": elapsed, "timed_out": elapsed > timeout,
            "n_viol": n_viol, "iters": iters, "n_repairs": n_repairs,
            **{f"viol_{r}": by_rule[r] for r in ("R1", "R2", "R3", "R4")},
            "final_board": json.dumps(final), "trace": json.dumps(trace)}


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa por (method, heuristic, difficulty) e calcula médias."""
    g = df.groupby(["method", "heuristic", "difficulty"], sort=False)
    out = g.agg(runs=("solved", "size"), solve_rate=("solved", "mean"),
                time_mean=("time", "mean"), iters_mean=("iters", "mean"),
                n_viol_mean=("n_viol", "mean"), n_repairs_mean=("n_repairs", "mean"))
    return out.round(3)


def _job(args):
    import torch
    torch.set_num_threads(1)
    board, method, heuristic, seed, timeout, extra = args
    r = _run(board, method, timeout, seed, heuristic)
    r.update(extra)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--methods", nargs="+",
                    default=["ltn", "lbm", "ltn+maxsat", "lbm+maxsat"])
    ap.add_argument("--heuristics", nargs="+", default=["degree", "random", "greedy"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2])
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    args = ap.parse_args()

    bench = load_benchmark(args.benchmark)
    jobs = []
    for i, row in bench.iterrows():
        extra = {"difficulty": row["difficulty"], "board_idx": i,
                 "initial_board": json.dumps(row["board"])}
        for m in args.methods:
            hs = args.heuristics if m.endswith("+maxsat") else [""]
            for h in hs:
                for s in args.seeds:
                    jobs.append((row["board"], m, h, s, args.timeout, extra))

    print(f"{len(jobs)} execuções em {args.workers} processos...")
    rows, t0 = [], time.time()
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(_job, j) for j in jobs]
        for n, f in enumerate(as_completed(futs), 1):
            rows.append(f.result())
            if n % 25 == 0 or n == len(jobs):
                print(f"  {n}/{len(jobs)}  ({time.time() - t0:.0f}s)", flush=True)

    df = pd.DataFrame(rows).sort_values(["board_idx", "method", "heuristic", "seed"])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print("\n=== Resumo ===")
    print(summarize(df).to_string())


if __name__ == "__main__":
    main()
