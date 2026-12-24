import random

import chess


def choisir_coup(board: chess.Board) -> chess.Move | None:
    if board.is_game_over():
        return None

    return random.choice(list(board.legal_moves))
