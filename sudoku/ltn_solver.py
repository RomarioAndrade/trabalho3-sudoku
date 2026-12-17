"""Solucionador LTN para Sudoku 4x4 (raciocínio por diferenciação).

Usa a biblioteca LTNtorch (pip install LTNtorch; importada como `ltn`).
O template chama ltn.Forall, ltn.Exists, ltn.Not, ltn.And, ltn.Implies e
ltn.eq; o LTNtorch não tem esses nomes prontos, então eles são definidos
logo abaixo a partir dos operadores fuzzy da biblioteca.
"""
from __future__ import annotations
import time
import torch
import ltn
from typing import List
from .kb import N, build_kb


# ---------------------------------------------------------------------------
# Operadores fuzzy (semântica do LTN)
# ---------------------------------------------------------------------------
class AggregProbSum(ltn.fuzzy_ops.AggregationOperator):
    """Agregador existencial por soma probabilística: 1 - PROD(1 - x).

    É o OR iterado da lógica produto. O Exists padrão do LTN (pMean) dá a
    mesma nota para "um valor = 1, os outros = 0" e para "todos = 0.5", então
    o gradiente não força uma escolha única e o treino estagna (sat ~0.47).
    Com a soma probabilística, a configuração one-hot vale exatamente 1.
    """

    def __call__(self, xs, dim=None, keepdim=False, mask=None):
        out = 1.0 - xs
        dims = dim if isinstance(dim, tuple) else (dim,)
        for d in sorted(dims, reverse=True):   # torch.prod só aceita 1 eixo
            out = torch.prod(out, dim=d, keepdim=keepdim)
        return 1.0 - out


ltn.Not     = ltn.Connective(ltn.fuzzy_ops.NotStandard())          # 1 - a
ltn.And     = ltn.Connective(ltn.fuzzy_ops.AndProd())              # a * b
ltn.Implies = ltn.Connective(ltn.fuzzy_ops.ImpliesReichenbach())   # 1 - a + a*b
ltn.Forall  = ltn.Quantifier(ltn.fuzzy_ops.AggregPMeanError(p=2), quantifier="f")
ltn.Exists  = ltn.Quantifier(AggregProbSum(), quantifier="e")
ltn.eq      = ltn.Predicate(func=lambda a, b: (a == b).float().squeeze(-1))


class LTNSudoku(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.x_tensor = torch.nn.Parameter(torch.zeros(N, N, N))

    def x(self, r, c, k):
        return torch.sigmoid(self.x_tensor[r.long(), c.long(), k.long()])

    def x_block(self, b, dr, dc, k):
        xb = (self.x_tensor
              .reshape(2, 2, 2, 2, N)
              .permute(0, 2, 1, 3, 4)
              .reshape(4, 2, 2, N))
        return torch.sigmoid(xb[b.long(), dr.long(), dc.long(), k.long()])

SatAgg = ltn.fuzzy_ops.SatAgg(ltn.fuzzy_ops.AggregPMeanError(p=2))


def compute_R1(x_fn, r, c, k, k1, k2) -> torch.Tensor:
    """R1: cada célula tem exatamente um número (FORNECIDO como referência)."""
    at_least = ltn.Exists(k, x_fn(r, c, k))
    neq      = ltn.Not(ltn.eq(k1, k2))
    both     = ltn.And(x_fn(r, c, k1), x_fn(r, c, k2))
    at_most  = ltn.Forall(k1, ltn.Forall(k2, ltn.Implies(neq, ltn.Not(both))))
    return ltn.Forall(r, ltn.Forall(c, ltn.And(at_least, at_most)))


def compute_R2(x_fn, r, c, k, c1, c2) -> torch.Tensor:
    """R2: cada número 1x por linha (mesmo padrão de R1)."""
    #Existe pelo menos uma vez na coluna c , x_fn(linha,coluna,K-valor)
    at_least    = ltn.Exists(c, x_fn(r, c, k))
    # A condição de que c1 e c2 são colunas diferentes
    neq         = ltn.Not(ltn.eq(c1, c2))
    # A célula tem k na coluna c1 E na coluna c2? (Não pode! mesmo K)
    both        = ltn.And(x_fn(r, c1, k),x_fn(r, c2, k))
    # Parte B: No máximo uma vez (Para todo par c1, c2: se são diferentes, NÃO pode ocorrer 'both')
    at_most     = ltn.Forall(c1, ltn.Forall(c2, ltn.Implies(neq, ltn.Not(both))))
    # Juntando tudo: Para toda linha e todo número, (A) E (B)
    return ltn.Forall(r,ltn.Forall(k,ltn.And(at_least, at_most)))


def compute_R3(x_fn, r, c, k, r1, r2) -> torch.Tensor:
    """R3: cada número 1x por coluna."""

    at_least    = ltn.Exists(r, x_fn(r, c, k))
    neq         = ltn.Not(ltn.eq(r1,r2))
    both        = ltn.And(x_fn(r1, c, k),x_fn(r2, c, k))
    at_most     = ltn.Forall(r1,ltn.Forall(r2,ltn.Implies(neq,ltn.Not(both))))
    return ltn.Forall(c,ltn.Forall(k,ltn.And(at_least,at_most)))


def compute_R4(x_fn_block, b, k, dr, dc, dr1, dc1, dr2, dc2) -> torch.Tensor:
    """R4: cada número 1x por bloco 2x2."""
    # Parte A: k aparece em pelo menos uma célula (dr, dc) do bloco b
    at_least = ltn.Exists(dr, ltn.Exists(dc, x_fn_block(b, dr, dc, k)))

    # As células (dr1,dc1) e (dr2,dc2) são DIFERENTES se
    # NÃO for verdade que (mesma linha E mesma coluna)
    neq = ltn.Not(ltn.And(ltn.eq(dr1, dr2), ltn.eq(dc1, dc2)))

    # k está nas duas células ao mesmo tempo?
    both = ltn.And(x_fn_block(b, dr1, dc1, k), x_fn_block(b, dr2, dc2, k))

    # Parte B: para todo par de células, se são diferentes, NÃO pode ocorrer 'both'
    at_most = ltn.Forall(dr1, ltn.Forall(dc1,
                                         ltn.Forall(dr2, ltn.Forall(dc2,
                                                                    ltn.Implies(neq, ltn.Not(both))))))

    # Para todo bloco e todo número: (A) E (B)
    return ltn.Forall(b, ltn.Forall(k, ltn.And(at_least, at_most)))


def prefilled_loss(x_tensor, board):
    mask = torch.zeros(N, N, N)
    for r in range(N):
        for c in range(N):
            k = board[r][c]
            if k > 0:
                mask[r, c, k - 1] = 1.0
    probs = torch.sigmoid(x_tensor)
    return ((1.0 - probs) * mask).pow(2).sum()


def ltn_loss(model, board, lambda_prefilled=10.0):
    """L = (1 - SatAgg(R1,R2,R3,R4)) + lambda * prefilled_loss."""

    # 1) Variáveis do LTN: cada uma percorre os índices 0..3 (ou 0..1 dentro do bloco)
    V = lambda nome, n=N: ltn.Variable(nome, torch.arange(n).float())
    r, c, k = V("r"), V("c"), V("k")
    k1, k2, c1, c2, r1, r2 = V("k1"), V("k2"), V("c1"), V("c2"), V("r1"), V("r2")
    b = V("b")
    dr, dc, dr1, dc1, dr2, dc2 = (V(n, 2) for n in ["dr", "dc", "dr1", "dc1", "dr2", "dc2"])

    # 2) Predicados: embrulham as funções x e x_block do modelo
    x  = ltn.Predicate(func=lambda r, c, k: model.x(r, c, k).squeeze(-1))
    xb = ltn.Predicate(func=lambda b, dr, dc, k: model.x_block(b, dr, dc, k).squeeze(-1))

    # 3) Grau de verdade de cada regra
    R1 = compute_R1(x,  r, c, k, k1, k2)
    R2 = compute_R2(x,  r, c, k, c1, c2)
    R3 = compute_R3(x,  r, c, k, r1, r2)
    R4 = compute_R4(xb, b, k, dr, dc, dr1, dc1, dr2, dc2)

    # 4) Agrega e monta a perda
    sat  = SatAgg(R1, R2, R3, R4)
    loss = (1.0 - sat) + lambda_prefilled * prefilled_loss(model.x_tensor, board)

    rules = [R1.value.item(), R2.value.item(), R3.value.item(), R4.value.item()]
    return loss, sat, rules


def _count_rule_violations(sol, hard_clauses) -> int:
    """Nº de cláusulas R1–R4 violadas pelo tabuleiro discreto `sol`."""
    viol = 0
    for cl in hard_clauses:
        if not any((sol[r - 1][c - 1] == k) == (s == +1) for (r, c, k, s) in cl):
            viol += 1
    return viol


CHECK_EVERY = 10   # a cada quantas iterações o tabuleiro é checado contra R1–R4


def solve(board, max_iter=2000, lr=1e-2, lambda_prefilled=10.0, seed=0) -> dict:
    """Loop de treino com Adam. Retorna dict com 'board', 'sat', 'iters',
    'converged', 'trace', 'n_viol', 'rules' e 'time'.

    - A inicialização é aleatória (N(0, 0.1)) e controlada por `seed`, para
      que sementes diferentes possam levar a soluções diferentes.
    - Critério de parada: a cada CHECK_EVERY passos o tabuleiro é discretizado
      (argmax) e checado contra R1–R4; o treino para quando não há violações
      ou quando chega a `max_iter`.
    - Os experimentos usam os padrões do template (max_iter=2000, lr=1e-2).
    """
    check_every = CHECK_EVERY
    torch.manual_seed(seed)
    model = LTNSudoku()
    with torch.no_grad():
        model.x_tensor.normal_(0.0, 0.1)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    hard = [cl for cl in build_kb([[0] * N for _ in range(N)])]   # R1–R4 (448)

    trace, t0 = [], time.time()
    sol, n_viol, it = None, None, 0
    for it in range(1, max_iter + 1):
        opt.zero_grad()
        loss, sat, rules = ltn_loss(model, board, lambda_prefilled)
        loss.backward()
        opt.step()
        if it % check_every == 0 or it == max_iter:
            sol = extract_solution(model, board)
            n_viol = _count_rule_violations(sol, hard)
            trace.append({"iter": it, "loss": loss.item(), "sat": sat.item(),
                          "rules": rules, "n_viol": n_viol})
            if n_viol == 0:
                break

    return {"board": sol, "sat": sat.item(), "iters": it,
            "converged": n_viol == 0, "n_viol": n_viol, "rules": rules,
            "trace": trace, "time": time.time() - t0}


def extract_solution(model, board):
    """argmax_k sigmoid(x_tensor[r,c,k]); preserva fixas.

    Como a sigmoide é monótona, argmax de sigmoid(x) == argmax de x.
    """
    best = (model.x_tensor.detach().argmax(dim=-1) + 1).tolist()   # k em 1..4
    return [[board[r][c] if board[r][c] != 0 else best[r][c]
             for c in range(N)] for r in range(N)]
