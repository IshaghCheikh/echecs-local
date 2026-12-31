"""Linear TD(0). All scores and rewards are from White's perspective."""
from math import sumprod
import chess

NAMES = ['pawn', 'knight', 'bishop', 'rook', 'queen', 'center', 'check']
INITIAL = [.04, .12, .13, .20, .36, .005, .005]
ALPHA, GAMMA = .003, .995


def features(board):
    white, black = board.occupied_co[chess.WHITE], board.occupied_co[chess.BLACK]
    masks = (board.pawns, board.knights, board.bishops, board.rooks,
             board.queens, chess.BB_CENTER)
    x = [(m & white).bit_count() - (m & black).bit_count() for m in masks]
    x.append((1 if board.turn == chess.BLACK else -1) if board.is_check() else 0)
    return x


def reward(outcome):
    if outcome is None or outcome.winner is None:
        return 0
    return 1 if outcome.winner == chess.WHITE else -1


def update(weights, x, r, next_x):
    # None denotes a terminal state, whose future value is always zero.
    target = r if next_x is None else r + GAMMA * sumprod(weights, next_x)
    error = target - sumprod(weights, x)
    for i, feature in enumerate(x):
        weights[i] += ALPHA * error * feature
    return error


def choose(board, weights, rng, epsilon=0):
    if board.is_game_over():
        return None
    moves = list(board.legal_moves)
    if epsilon and rng.random() < epsilon:
        return rng.choice(moves)
    sign = 1 if board.turn == chess.WHITE else -1
    best, candidates = float('-inf'), []
    for move in moves:
        board.push(move)
        try:
            outcome = board.outcome()
            if outcome:
                score = sign * reward(outcome)
            else:
                value = sumprod(weights, features(board))
                # Keep forced wins above all heuristic scores.
                score = sign * GAMMA * max(-1, min(1, value))
        finally:
            board.pop()
        if score > best:
            best, candidates = score, [move]
        elif score == best:
            candidates.append(move)
    return rng.choice(candidates)
