"""Record greedy self-play. Rendering requires rsvg-convert and ffmpeg."""
import argparse
import json
import random
from .td import NAMES
from subprocess import run
from tempfile import TemporaryDirectory
import chess
import chess.pgn
import chess.svg
from .train import ROOT, play
from .trained import WEIGHTS, MODEL


def frame(board, title, games):
    svg = chess.svg.board(board, lastmove=board.peek() if board.move_stack else None,
                          check=board.king(board.turn) if board.is_check() else None,
                          colors={'square light': '#ede8d6', 'square dark': '#619488',
                                  'square light lastmove': '#ffe189', 'square dark lastmove': '#ebb956',
                                  'margin': '#142930'})
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="720" height="844">
    <rect width="720" height="844" fill="#142930"/>
    <g font-family="Helvetica, sans-serif" fill="#f3f1df">
    <text x="26" y="46" font-weight="bold" font-size="26">TD(0)   /   Self-play</text>
    <text x="694" y="46" text-anchor="end" font-size="22" fill="#99d7c6">{games} training games</text>
    <text x="26" y="817" font-size="25">{title}</text>
    <text x="694" y="817" text-anchor="end" fill="#ffe189" font-size="22">{board.result() if board.is_game_over() else ('White' if board.turn else 'Black')+' to move'}</text>
    </g><g transform="translate(0 60)">{svg.replace('<svg ', '<svg width="720" height="720" ', 1)}</g></svg>'''


def record(seed=0, extra=0):
    games, weights, stem = MODEL['games'], WEIGHTS, 'selfplay'
    if extra:
        data = json.loads((ROOT / 'checkpoints' / f'extra_{extra}.json').read_text())
        games = data['base']['games'] + data['extra_games']
        weights = [data['weights'][key] for key in NAMES]
        stem = f'selfplay_{games}'
    final = play(weights, random.Random(seed), 0, False)
    game = chess.pgn.Game.from_board(final)
    game.headers.update(Event='TD(0) self-play', White='TD White', Black='TD Black')
    print(game)
    (ROOT / f'{stem}.pgn').write_text(str(game)+'\n')
    board = chess.Board()
    title = 'Starting position'
    with TemporaryDirectory() as tmp:
        for i, move in enumerate([None, *final.move_stack]):
            if move:
                title = board.variation_san([move])
                board.push(move)
                if board.is_checkmate():
                    title += '   ·   Checkmate'
            run(['rsvg-convert', '-o', f'{tmp}/{i:04}.png'],
                input=frame(board, title, games).encode(), check=True)
        run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '5/4', '-i', tmp+'/%04d.png',
             '-vf', 'fps=25,tpad=stop_mode=clone:stop_duration=3', '-pix_fmt', 'yuv420p',
             '-c:v', 'libx264', '-movflags', '+faststart', str(ROOT/f'{stem}.mp4')], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--extra', type=int, default=0)
    parser.add_argument('--seed', type=int, default=0)
    args = parser.parse_args()
    record(args.seed, args.extra)
