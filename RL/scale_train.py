"""Parallel TD(0) self-play, with independent random streams per batch."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from .train import ROOT, MODEL, NAMES, ALPHA, GAMMA, play
import random
import json
from collections import Counter

OUT = ROOT / 'checkpoints'


def batch(args):
    initial, seed = args
    weights = initial.copy()
    rng = random.Random(seed)
    results = Counter()
    for _ in range(25):
        board = play(weights, rng, .20, True)
        results[board.result()] += 1
        results['plies'] += len(board.move_stack)
    return weights, results


def run(games):
    OUT.mkdir(exist_ok=True)
    model = json.loads(MODEL.read_text())
    weights = [model['weights'][name] for name in NAMES]
    counts = Counter()
    with ProcessPoolExecutor(max_workers=8) as pool:
        for n in range(200, games+1, 200):
            path = OUT / f'extra_{n}.json'
            if path.exists():
                saved = json.loads(path.read_text())
                if saved['base'] != model or (saved['alpha'],saved['gamma']) != (ALPHA,GAMMA):
                    raise ValueError('Different starting model or parameters')
                weights = [saved['weights'][name] for name in NAMES]
                counts = Counter(saved['counts'])
                continue
            runs = list(pool.map(batch, [(weights, n*10+i) for i in range(8)]))
            weights = [sum(column)/8 for column in zip(*(w for w,_ in runs))]
            for _, results in runs:
                counts.update(results)
            data = dict(base=model, extra_games=n, counts=counts, alpha=ALPHA, gamma=GAMMA,
                        weights=dict(zip(NAMES, weights)))
            tmp = path.with_suffix('.tmp')
            tmp.write_text(json.dumps(data, indent=2)+'\n')
            tmp.replace(path)
            print(n, counts, [round(v,4) for v in weights], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--games', type=int, default=10000)
    args = parser.parse_args()
    if args.games <= 0 or args.games % 200:
        parser.error('Choose a positive multiple of 200')
    run(args.games)
