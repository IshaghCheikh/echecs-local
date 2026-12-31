"""Train online, saving a reproducible snapshot and self-play history."""
from collections import Counter
import json
from pathlib import Path
import random
import chess
from .td import INITIAL, NAMES, ALPHA, GAMMA, choose, features, reward, update

ROOT = Path(__file__).parent
MODEL = ROOT / 'weights.json'


def play(weights, rng, epsilon, learn):
    board = chess.Board()
    while not (outcome := board.outcome()):
        x = features(board)
        board.push(choose(board, weights, rng, epsilon))
        if learn:
            result = board.outcome()
            update(weights, x, reward(result), None if result else features(board))
    return board


def train(games=120, seed=42):
    rng = random.Random(seed)
    weights = INITIAL.copy()
    counts = Counter()
    history = []
    for n in range(1, games + 1):
        board = play(weights, rng, .20, True)
        counts[board.result()] += 1
        history.append(dict(result=board.result(), moves=[m.uci() for m in board.move_stack],
                            weights=weights.copy()))
        if n % 10 == 0:
            print(n, counts, [round(w, 4) for w in weights], flush=True)
    (ROOT / 'training.json').write_text(json.dumps(history))
    MODEL.write_text(json.dumps(dict(games=games, seed=seed, alpha=ALPHA, gamma=GAMMA,
                                     weights=dict(zip(NAMES, weights))), indent=2)+'\n')


if __name__ == '__main__':
    train()
