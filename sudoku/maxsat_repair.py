"""Laço de reparo inspirado em MaxSAT (raciocínio simbólico sobre a KB).

Uso:
    from .maxsat_repair import repair
    result = repair(
        board     = [[1,0,0,0],[0,0,4,0],[0,3,0,0],[0,0,0,2]],
        solver_fn = lambda b: ltn_solve(b, max_iter=500),
        clauses   = build_kb(board),
        heuristic = 'degree',    # 'degree' | 'random' | 'greedy'
        max_iter  = 10,
    )
"""
from __future__ import annotations
import copy
import inspect
import random
import time
from typing import Callable, Dict, List, Tuple
from .kb import Clause, build_kb, N


def _eval_literal(board, lit):
    r, c, k, sign = lit
    cell = board[r - 1][c - 1]
    if cell == 0:
        return 0
    is_true = (cell == k)
    return int(is_true) if sign == +1 else int(not is_true)


def clause_satisfied(board, clause) -> bool:
    return any(_eval_literal(board, lit) for lit in clause)


def count_violations(board, clauses) -> int:
    return sum(1 for cl in clauses if not clause_satisfied(board, cl))


def violated_clauses(board, clauses) -> List[int]:
    return [i for i, cl in enumerate(clauses)
            if not clause_satisfied(board, cl)]


def _cells_of_clause(clause):
    seen = set()
    cells = []
    for (r, c, _, _) in clause:
        if (r, c) not in seen:
            seen.add((r, c))
            cells.append((r, c))
    return cells


# ---------------------------------------------------------------------------
# Candidatas a reset
# ---------------------------------------------------------------------------
def _peers(r, c):
    """Células na mesma linha, coluna ou bloco 2x2 que (r, c) (1-indexado)."""
    br, bc = (r - 1) // 2, (c - 1) // 2
    return {(rr, cc) for rr in range(1, N + 1) for cc in range(1, N + 1)
            if (rr, cc) != (r, c)
            and (rr == r or cc == c or ((rr - 1) // 2, (cc - 1) // 2) == (br, bc))}


def candidate_cells(clue_board, clauses, violadas):
    """Pistas que podem ser relaxadas (resetadas para 0).

    1º: pistas que aparecem diretamente em alguma cláusula violada.
    2º (se não houver): pistas "vizinhas" (mesma linha/coluna/bloco) de alguma
        célula de cláusula violada. Isso cobre o caso em que o solver só erra
        células livres porque as pistas ao redor tornam o tabuleiro impossível.
    """
    clues = {(r, c) for r in range(1, N + 1) for c in range(1, N + 1)
             if clue_board[r - 1][c - 1] != 0}
    cells = set()
    for i in violadas:
        cells.update(_cells_of_clause(clauses[i]))
    direct = sorted(clues & cells)
    if direct:
        return direct
    near = set()
    for (r, c) in cells:
        near |= _peers(r, c)
    return sorted(clues & near)


def _degree(cell, clauses, violadas):
    """Nº de cláusulas violadas que tocam `cell` ou um vizinho dela."""
    zone = _peers(*cell) | {cell}
    direct = sum(1 for i in violadas if cell in _cells_of_clause(clauses[i]))
    near = sum(1 for i in violadas if zone & set(_cells_of_clause(clauses[i])))
    return (direct, near)     # desempate: primeiro conexão direta, depois vizinhança


# ---------------------------------------------------------------------------
# Heurísticas
# ---------------------------------------------------------------------------
def _violated_cells(clauses, violadas):
    """Células que aparecem em alguma cláusula violada."""
    return sorted({cell for i in violadas for cell in _cells_of_clause(clauses[i])})


def _pick_degree(board, clauses, violadas, k, cands):
    ranked = sorted(cands, key=lambda cell: _degree(cell, clauses, violadas),
                    reverse=True)
    return ranked[:k]


def _pick_random(board, clauses, violadas, k, rng, cands):
    rng = rng or random.Random()
    return rng.sample(list(cands), min(k, len(cands)))


def _pick_greedy(board, clauses, violadas, k, cands):
    def remaining(cell):
        r, c = cell
        best = None
        for val in range(1, N + 1):
            trial = [row[:] for row in board]
            trial[r - 1][c - 1] = val
            v = count_violations(trial, clauses)
            best = v if best is None else min(best, v)
        return best

    scored = [(remaining(cell), tuple(-d for d in _degree(cell, clauses, violadas)), cell)
              for cell in cands]
    scored.sort()
    return [cell for (_, _, cell) in scored[:k]]


def heuristic_degree(board, clauses, violadas, k=1):
    """Reseta as k células em mais cláusulas violadas.

    Inspirada no Breakout (Morris, 1993) / grau de conflito (Dechter, 2003):
    a célula mais envolvida em conflitos é a mais provável de estar errada.
    `board` é a solução proposta. No laço `repair`, as candidatas são só as
    pistas (ver `candidate_cells`).
    """
    return _pick_degree(board, clauses, violadas, k, _violated_cells(clauses, violadas))


def heuristic_random(board, clauses, violadas, k=1, rng=None):
    """Escolhe k células aleatórias entre as violadas (baseline, Selman et al. 1994)."""
    return _pick_random(board, clauses, violadas, k, rng, _violated_cells(clauses, violadas))


def heuristic_greedy(board, clauses, violadas, k=1):
    """Para cada célula candidata, testa reset e conta violações restantes;
    escolhe as k que mais reduzem (análoga a Cai & Lei, 2020).

    "Testar o reset" = liberar a célula e deixá-la assumir o melhor valor
    possível (1..4) na solução proposta; o escore é o nº de violações que
    sobram. Empates são desfeitos pelo grau (heurística degree).
    """
    return _pick_greedy(board, clauses, violadas, k, _violated_cells(clauses, violadas))


HEURISTICS = {
    'degree': heuristic_degree,
    'random': heuristic_random,
    'greedy': heuristic_greedy,
}


RULES = ("R1", "R2", "R3", "R4")
CLAUSES_PER_RULE = 112      # 16 grupos x (1 cláusula de 4 + 6 binárias)


def rule_of_index(i: int) -> str:
    """Regra da i-ésima cláusula de build_kb (ordem R1, R2, R3, R4, R5).

    A regra é identificada pela posição, não pela forma: algumas cláusulas
    binárias são idênticas em R2 e R4 (ex.: NOT x_{1,1,k} OR NOT x_{1,2,k},
    mesma linha E mesmo bloco), então a forma sozinha é ambígua.
    """
    return RULES[i // CLAUSES_PER_RULE] if i < 4 * CLAUSES_PER_RULE else "R5"


def violations_by_rule(board, clauses) -> Dict[str, int]:
    """Conta cláusulas violadas por regra (`clauses` na ordem de build_kb)."""
    out = {"R1": 0, "R2": 0, "R3": 0, "R4": 0, "R5": 0}
    for i in violated_clauses(board, clauses):
        out[rule_of_index(i)] += 1
    return out


# ---------------------------------------------------------------------------
# Laço principal
# ---------------------------------------------------------------------------
def _call_solver(solver_fn, board, seed):
    """Chama solver_fn(board, seed=...) se ele aceitar `seed`; senão solver_fn(board).
    Com seed diferente a cada iteração, um re-solve sem reset ainda pode mudar."""
    try:
        params = inspect.signature(solver_fn).parameters
    except (TypeError, ValueError):
        params = {}
    if "seed" in params:
        return solver_fn(board, seed=seed)
    return solver_fn(board)


def repair(board, solver_fn, clauses=None, heuristic="degree",
           max_iter=10, k_reset=1, seed=0, verbose=True) -> Dict:
    """Laço de reparo estilo MaxSAT.

    R1–R4 são cláusulas hard; as pistas (R5) são soft. A cada iteração:
      1. resolve o tabuleiro atual T' com o solver (LTN ou LBM);
      2. conta as cláusulas R1–R4 violadas pela solução proposta s;
      3. se v = 0, termina (solução válida para T');
      4. senão, a heurística escolhe k_reset pistas para relaxar: T'[r][c] := 0;
      5. repete até convergir ou atingir max_iter.

    Retorna dict: 'solved', 'board', 'n_repairs', 'history', 'relaxed',
    'iters', 'n_viol', 'time'. O 'history' é lista de dicts com 'iter',
    'n_viol', 'viol_by_rule', 'reset_cells', 'board'. Deve ser mostrado no relatório.
    """
    if heuristic not in HEURISTICS:
        raise ValueError(f"heurística desconhecida: {heuristic}")
    if clauses is None:
        clauses = build_kb(board)
    hard = [cl for cl in clauses if len(cl) > 1]          # R1–R4 (448)
    rng = random.Random(seed)
    current = copy.deepcopy(board)
    history, relaxed = [], []
    t0 = time.time()
    sol, n_viol = None, None

    for it in range(1, max_iter + 1):
        res = _call_solver(solver_fn, current, seed + it - 1)
        sol = res["board"]
        violadas = violated_clauses(sol, hard)
        n_viol = len(violadas)
        entry = {"iter": it, "n_viol": n_viol,
                 "viol_by_rule": violations_by_rule(sol, hard),
                 "reset_cells": [], "board": copy.deepcopy(sol),
                 "solver_iters": res.get("iters"), "solver_time": res.get("time"),
                 "solver_trace": res.get("trace"), "clues": copy.deepcopy(current)}
        history.append(entry)
        if verbose:
            print(f"[maxsat:{heuristic}] iter {it}: {n_viol} violações "
                  f"{entry['viol_by_rule']}")
        if n_viol == 0:
            break
        if it == max_iter:
            break

        cands = candidate_cells(current, hard, violadas)
        # mesmas regras das heurísticas públicas, restritas às pistas candidatas
        if heuristic == "random":
            chosen = _pick_random(sol, hard, violadas, k_reset, rng, cands)
        elif heuristic == "greedy":
            chosen = _pick_greedy(sol, hard, violadas, k_reset, cands)
        else:
            chosen = _pick_degree(sol, hard, violadas, k_reset, cands)
        for (r, c) in chosen:
            current[r - 1][c - 1] = 0
        relaxed.extend(chosen)
        entry["reset_cells"] = list(chosen)
        if verbose:
            print(f"[maxsat:{heuristic}]   reset {chosen}")

    return {"solved": n_viol == 0, "board": sol, "n_repairs": len(relaxed),
            "relaxed": relaxed, "history": history, "iters": len(history),
            "n_viol": n_viol, "time": time.time() - t0}
