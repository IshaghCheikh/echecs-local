"""Play both colors from identical seeded four-ply openings."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import argparse
import json
import random

import chess
from .scale_train import OUT, NAMES, MODEL
from .td import choose


def pair(args):
    challenger, baseline, seed = args
    rng = random.Random(seed)
    opening = chess.Board()
    for _ in range(4):
        opening.push(rng.choice(list(opening.legal_moves)))
    results = Counter()
    for color in chess.COLORS:
        board = opening.copy()
        ties = random.Random(seed + 50000)
        while not (outcome := board.outcome()):
            weights = challenger if board.turn == color else baseline
            board.push(choose(board, weights, ties))
        if outcome.winner is None:
            results['draw'] += 1
        else:
            results['win' if outcome.winner == color else 'loss'] += 1
    return results


def compare(n, pairs, offset, pool):
    data = json.loads((OUT / f'extra_{n}.json').read_text())
    assert data['base'] == json.loads(MODEL.read_text())
    start = [data['base']['weights'][key] for key in NAMES]
    end = [data['weights'][key] for key in NAMES]
    total = Counter()
    for result in pool.map(pair, [(end, start, offset+i) for i in range(pairs)]):
        total.update(result)
    score = (total['win'] + total['draw']/2) / (2*pairs)
    report = dict(extra_games=n, pairs=pairs, offset=offset, results=total, score=score)
    print(report, flush=True)
    (OUT / f'match_{n}_{offset}_{pairs}.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('checkpoints', type=int, nargs='+')
    parser.add_argument('--pairs', type=int, default=50)
    parser.add_argument('--offset', type=int, default=30000)
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for n in args.checkpoints:
            compare(n, args.pairs, args.offset, pool)
