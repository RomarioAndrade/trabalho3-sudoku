"""Gera o benchmark de 30 tabuleiros 4x4 (10 por dificuldade).

Uso:
    python -m sudoku.generate_benchmark --out data/benchmark.csv

Os 6 tabuleiros de data/sample_boards.csv (fornecidos no template) são
mantidos com o rótulo original; o resto é gerado com semente fixa, então o
arquivo é reprodutível. Critérios de dificuldade:

    easy   : 6 pistas, solução única
    medium : 4 pistas, solução única (o mínimo para 4x4)
    hard   : 4 pistas, tabuleiro INCONSISTENTE (0 soluções -> exige MaxSAT)
             ou com várias soluções (o solver precisa "escolher" uma)

Obs.: o template já traz 1 tabuleiro 'medium' inconsistente; ele foi mantido.
"""
from __future__ import annotations
import argparse
import csv
import itertools
import random
from pathlib import Path

N = 4
PERMS = list(itertools.permutations(range(1, N + 1)))


def _valid(grid) -> bool:
    for c in range(N):
        if sorted(grid[r][c] for r in range(N)) != [1, 2, 3, 4]:
            return False
    for br in (0, 2):
        for bc in (0, 2):
            if sorted(grid[r][c] for r in (br, br + 1) for c in (bc, bc + 1)) != [1, 2, 3, 4]:
                return False
    return True


def all_solutions(board):
    """Todas as soluções por força bruta (4x4 é pequeno: 24^4 combinações)."""
    cand = [[p for p in PERMS if all(board[r][c] in (0, p[c]) for c in range(N))]
            for r in range(N)]
    return [s for s in itertools.product(*cand) if _valid(s)]


ALL_GRIDS = all_solutions([[0] * N for _ in range(N)])     # 288 grades válidas


def _clues_from(grid, n, rng):
    cells = rng.sample([(r, c) for r in range(N) for c in range(N)], n)
    board = [[0] * N for _ in range(N)]
    for (r, c) in cells:
        board[r][c] = grid[r][c]
    return board


def gen_unique(n_clues, rng):
    while True:
        b = _clues_from(rng.choice(ALL_GRIDS), n_clues, rng)
        if len(all_solutions(b)) == 1:
            return b


def gen_multi(n_clues, rng):
    while True:
        b = _clues_from(rng.choice(ALL_GRIDS), n_clues, rng)
        if len(all_solutions(b)) >= 2:
            return b


def gen_inconsistent(n_clues, rng):
    """Pistas sem conflito direto (nenhum número repetido em linha/coluna/bloco),
    mas sem solução: a inconsistência só aparece raciocinando sobre a KB."""
    while True:
        b = [[0] * N for _ in range(N)]
        cells = rng.sample([(r, c) for r in range(N) for c in range(N)], n_clues)
        ok = True
        for (r, c) in cells:
            k = rng.randint(1, N)
            peers = [(rr, cc) for rr in range(N) for cc in range(N)
                     if (rr == r or cc == c or (rr // 2, cc // 2) == (r // 2, c // 2))]
            if any(b[rr][cc] == k for (rr, cc) in peers):
                ok = False
                break
            b[r][c] = k
        if ok and not all_solutions(b):
            return b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=Path, default=Path("data/sample_boards.csv"))
    ap.add_argument("--out", type=Path, default=Path("data/benchmark.csv"))
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    rng = random.Random(args.seed)

    rows = {"easy": [], "medium": [], "hard": []}
    for row in csv.reader(open(args.samples)):
        vals = list(map(int, row[:16]))
        rows[row[16]].append([vals[i * N:(i + 1) * N] for i in range(N)])

    seen = {tuple(map(tuple, b)) for bs in rows.values() for b in bs}

    def add(level, gen):
        while True:
            b = gen()
            key = tuple(map(tuple, b))
            if key not in seen:
                seen.add(key)
                rows[level].append(b)
                return

    while len(rows["easy"]) < 10:
        add("easy", lambda: gen_unique(6, rng))
    while len(rows["medium"]) < 10:
        add("medium", lambda: gen_unique(4, rng))
    # hard: metade inconsistente, metade com várias soluções
    n_incons = sum(1 for b in rows["hard"] if not all_solutions(b))
    while n_incons < 5:
        add("hard", lambda: gen_inconsistent(4, rng))
        n_incons += 1
    while len(rows["hard"]) < 10:
        add("hard", lambda: gen_multi(4, rng))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="") as f:
        w = csv.writer(f)
        for level in ("easy", "medium", "hard"):
            for b in rows[level]:
                w.writerow([v for row in b for v in row] + [level])

    for level in ("easy", "medium", "hard"):
        n_sol = [len(all_solutions(b)) for b in rows[level]]
        print(f"{level:6s}: {len(rows[level])} tabuleiros, nº de soluções = {n_sol}")


if __name__ == "__main__":
    main()
