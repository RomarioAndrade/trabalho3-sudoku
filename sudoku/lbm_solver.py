"""Solucionador LBM para Sudoku 4x4 (raciocínio por amostragem).

Cada cláusula C_i vira uma penalidade phi_i(x) = PROD_{l em C_i} (1 - val_x(l))
e a energia é E(x) = lambda * SUM_i phi_i(x). A distribuição
p(x) ~ exp(-E(x) / tau) concentra massa nas configurações que satisfazem a KB:
amostrar dela = gerar soluções. A inferência é feita por simulated annealing
(Metropolis-Hastings com temperatura decrescente) sobre as 64 variáveis x_{r,c,k}.
"""
from __future__ import annotations
import time
import numpy as np
from typing import List
from .kb import Clause, var_index, N


class LogicalBoltzmannMachine:
    TRACE_EVERY = 500   # passos entre dois registros do trace
    P_CELL = 0.8        # probabilidade da proposta "mover célula" (senão, flip)

    def __init__(self, clauses: List[Clause], lam: float = 10.0):
        self.clauses = clauses
        self.lam = lam
        self.free_cells = None   # células que o SA pode mudar (None = todas)
        self._clause_idx = self._precompute()
        # var_to_clauses[j] = índices das cláusulas que mencionam a variável j.
        # Ao trocar x_j, só essas cláusulas mudam de valor -> delta de energia local.
        self._var_to_clauses = [[] for _ in range(N * N * N)]
        for i, lits in enumerate(self._clause_idx):
            for (j, _) in lits:
                self._var_to_clauses[j].append(i)

    def _precompute(self):
        """Para cada cláusula, lista de (idx0, sign), com idx0 em 0..63."""
        return [[(var_index(r, c, k) - 1, sign) for (r, c, k, sign) in cl]
                for cl in self.clauses]

    def clause_violation(self, x: np.ndarray, i: int) -> float:
        """phi_i(x) = PROD (1 - val_x(l)).

        val_x(l) = x_j para literal positivo e 1 - x_j para negativo.
        Com x binário, phi_i = 1 se a cláusula está violada e 0 se satisfeita.
        """
        phi = 1.0
        for (j, sign) in self._clause_idx[i]:
            val = x[j] if sign == +1 else 1.0 - x[j]
            phi *= (1.0 - val)
        return phi

    def energy(self, x: np.ndarray) -> float:
        """E(x) = lambda * SUM_i phi_i(x)."""
        return self.lam * sum(self.clause_violation(x, i)
                              for i in range(len(self.clauses)))

    def n_violations(self, x: np.ndarray) -> int:
        """Número de cláusulas violadas."""
        return sum(1 for i in range(len(self.clauses))
                   if self.clause_violation(x, i) > 0.5)

    def _delta_energy(self, x: np.ndarray, changes) -> float:
        """Variação de energia se as variáveis em `changes` [(j, novo_valor)]
        forem alteradas. Só recalcula as cláusulas que mencionam essas variáveis."""
        affected = set()
        for (j, _) in changes:
            affected.update(self._var_to_clauses[j])
        before = sum(self.clause_violation(x, i) for i in affected)
        old = [(j, x[j]) for (j, _) in changes]
        for (j, v) in changes:
            x[j] = v
        after = sum(self.clause_violation(x, i) for i in affected)
        for (j, v) in old:
            x[j] = v
        return self.lam * (after - before)

    def _propose(self, x: np.ndarray, rng, p_cell: float, free_cells):
        """Gera uma proposta de mudança [(j, novo_valor)].

        - flip (prob. 1 - p_cell): troca um único bit x_j (proposta clássica).
        Só células livres (sem pista) são propostas: as pistas são evidência
        observada e ficam presas (clamped), como as unidades visíveis de um RBM
        durante a inferência. Sem isso a cadeia acha um Sudoku válido que viola
        pistas (cada pista pesa o mesmo que uma regra) e fica presa nele.

        - move de célula (prob. p_cell): escolhe uma célula (r,c) e um número k
          e coloca o one-hot de k nela (desliga os outros 3 bits da célula).
          Com só flips, mudar o número de uma célula exige passar por um estado
          que viola várias cláusulas, e o SA fica preso em mínimos locais.
        """
        cell = int(free_cells[rng.integers(len(free_cells))])   # (r-1)*N + (c-1)
        if rng.random() >= p_cell:
            j = cell * N + int(rng.integers(N))
            return [(j, 1.0 - x[j])]
        k = int(rng.integers(N))                 # 0..3
        base = cell * N
        return [(base + kk, 1.0 if kk == k else 0.0) for kk in range(N)
                if x[base + kk] != (1.0 if kk == k else 0.0)]

    def sample(self, x_init, n_steps=20_000, tau_init=5.0, tau_final=0.05,
               rng=None):
        """SA com Metropolis-Hastings. Retorna (best_x, best_energy, trace).

        A cada passo propõe uma mudança (flip de um bit ou move de célula, ver
        `_propose`) e aceita com probabilidade min(1, exp(-dE / tau)). A
        temperatura cai geometricamente de tau_init a tau_final. Para cedo se
        E = 0. O trace é lista de (step, energy, n_viol).

        Só as células em `self.free_cells` são propostas (None = todas);
        `solve` preenche esse atributo com as células sem pista.
        """
        rng = rng or np.random.default_rng()
        trace_every, p_cell = self.TRACE_EVERY, self.P_CELL
        x = np.array(x_init, dtype=float)
        free_cells = self.free_cells
        if free_cells is None:
            free_cells = np.arange(N * N)
        if len(free_cells) == 0:
            return x, self.energy(x), [(0, self.energy(x), self.n_violations(x))]
        e = self.energy(x)
        best_x, best_e = x.copy(), e
        trace = [(0, e, int(round(e / self.lam)))]
        decay = (tau_final / tau_init) ** (1.0 / max(1, n_steps - 1))
        tau = tau_init
        for step in range(1, n_steps + 1):
            changes = self._propose(x, rng, p_cell, free_cells)
            de = self._delta_energy(x, changes) if changes else 0.0
            if changes and (de <= 0 or rng.random() < np.exp(-de / tau)):
                for (j, v) in changes:
                    x[j] = v
                e += de
                if e < best_e - 1e-9:
                    best_x, best_e = x.copy(), e
            if step % trace_every == 0:
                trace.append((step, e, int(round(e / self.lam))))
            if best_e <= 1e-9:
                trace.append((step, best_e, 0))
                break
            tau *= decay
        return best_x, best_e, trace

    def solve(self, board, n_restarts=3, n_steps=20_000, seed=0) -> dict:
        """Retorna dict com 'x', 'board', 'energy', 'n_viol', 'trace',
        'converged', 'iters', 'restarts' e 'time'.

        Faz até `n_restarts` cadeias de SA (cada uma a partir do tabuleiro com
        ruído) e devolve a de menor energia; para na primeira com E = 0.
        """
        rng = np.random.default_rng(seed)
        t0 = time.time()
        self.free_cells = np.array([(r * N + c) for r in range(N) for c in range(N)
                                    if board[r][c] == 0])   # pistas ficam presas
        best = None
        total_steps = 0
        for restart in range(n_restarts):
            x0 = board_to_state(board, rng=rng)
            x, e, trace = self.sample(x0, n_steps=n_steps, rng=rng)
            total_steps += trace[-1][0]
            if best is None or e < best["energy"]:
                best = {"x": x, "energy": e, "trace": trace, "restart": restart}
            if e <= 1e-9:
                break
        n_viol = self.n_violations(best["x"])
        return {"x": best["x"], "board": state_to_board(best["x"], board),
                "energy": best["energy"], "n_viol": n_viol,
                "converged": n_viol == 0, "trace": best["trace"],
                "iters": total_steps, "restarts": restart + 1,
                "time": time.time() - t0}


def board_to_state(board, noise=0.1, rng=None):
    """Tabuleiro 4x4 -> x (64,) com ruído Bernoulli.

    Células preenchidas viram one-hot no valor da pista (sem ruído: são a
    evidência). Nas vazias cada bit começa em 1 com probabilidade `noise`.
    """
    rng = rng or np.random.default_rng()
    x = np.zeros(N * N * N)
    for r in range(1, N + 1):
        for c in range(1, N + 1):
            k = board[r - 1][c - 1]
            if k:
                x[var_index(r, c, k) - 1] = 1.0
    for r in range(1, N + 1):
        for c in range(1, N + 1):
            if not board[r - 1][c - 1]:
                for k in range(1, N + 1):
                    if rng.random() < noise:
                        x[var_index(r, c, k) - 1] = 1.0
    return x


def state_to_board(x, original):
    """x (64,) -> tabuleiro 4x4 preservando fixas.

    Para cada célula vazia no original, usa o k com x_{r,c,k} = 1 (o menor, se
    houver mais de um); se nenhum estiver ligado, a célula fica 0.
    """
    board = [[0] * N for _ in range(N)]
    for r in range(1, N + 1):
        for c in range(1, N + 1):
            if original[r - 1][c - 1]:
                board[r - 1][c - 1] = original[r - 1][c - 1]
                continue
            on = [k for k in range(1, N + 1) if x[var_index(r, c, k) - 1] > 0.5]
            board[r - 1][c - 1] = on[0] if on else 0
    return board
