"""Local spectator board. Each request computes one new move."""
import json
import random

import chess
import chess.svg
from flask import Flask, abort, request

from .td import NAMES, choose
from .train import ROOT
from .trained import MODEL, WEIGHTS

app = Flask(__name__)

def load_models():
    models = {MODEL['games']: WEIGHTS}
    for path in (ROOT / 'checkpoints').glob('extra_*.json'):
        checkpoint = json.loads(path.read_text())
        if checkpoint['base'] != MODEL:
            continue
        games = MODEL['games'] + checkpoint['extra_games']
        models[games] = tuple(checkpoint['weights'][key] for key in NAMES)
    return models


MODELS = load_models()


@app.get('/models')
def models():
    return sorted(MODELS)


@app.get('/')
def home():
    return app.send_static_file('live.html')


@app.post('/position')
def position():
    data = request.get_json()
    if not isinstance(data, dict) or not isinstance(data.get('moves'), list):
        abort(400)
    players = (data.get('black'), data.get('white'))
    if any(type(n) is not int or n not in MODELS for n in players):
        abort(400)
    board = chess.Board()
    for uci in data['moves']:
        if not isinstance(uci, str) or uci == '0000':
            abort(400)
        try:
            board.push_uci(uci)
        except ValueError:
            abort(400)
    san = None
    if data['advance'] and not board.is_game_over():
        weights = MODELS[players[board.turn]]
        move = choose(board, weights, random)
        san = board.san(move)
        board.push(move)
    outcome = board.outcome()
    status = ('White' if board.turn else 'Black') + ' to move'
    if outcome:
        status = {True:'White wins', False:'Black wins', None:'Draw'}[outcome.winner]
        status += ' · ' + outcome.termination.name.lower().replace('_', ' ')
    elif board.is_check():
        status += ' · Check'
    last = board.peek() if board.move_stack else None
    svg = chess.svg.board(board, lastmove=last, check=board.king(board.turn) if board.is_check() else None,
                          colors={'square light':'#f1e8d2','square dark':'#65998c',
                                  'square light lastmove':'#ffdf83','square dark lastmove':'#e6b958',
                                  'margin':'#132d32'})
    return dict(svg=svg, san=san, move=last.uci() if last else None, status=status, done=bool(outcome))


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5120)
