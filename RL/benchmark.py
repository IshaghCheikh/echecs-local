"""Alternate colors against random play and the original evaluation."""
from collections import Counter
import random
import chess
from .trained import WEIGHTS
from .td import INITIAL, choose


def match(opponent, seed):
    board = chess.Board()
    rng = random.Random(seed)
    color = seed % 2 == 0
    while not (outcome := board.outcome()):
        weights = WEIGHTS if board.turn == color else opponent
        move = choose(board, weights, rng) if weights else rng.choice(list(board.legal_moves))
        board.push(move)
    if outcome.winner is None:
        return 'draw'
    return 'win' if outcome.winner == color else 'loss'


if __name__ == '__main__':
    for opponent in (None, INITIAL):
        print('vs', opponent or 'random', Counter(match(opponent, i) for i in range(60)))
