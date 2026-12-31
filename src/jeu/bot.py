import random
import chess


VALEURS = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9
}

MAT = 10000


def evaluer(board: chess.Board) -> int:
    score = 0

    for piece, valeur in VALEURS.items():
        noirs = len(board.pieces(piece, chess.BLACK))
        blancs = len(board.pieces(piece, chess.WHITE))

        score += valeur * (noirs - blancs)

    return score


def minimax(board: chess.Board, profondeur: int, alpha: int = -MAT, beta: int = MAT) -> int:

    resultat = board.outcome()

    if resultat is not None:
        if resultat.winner is None:
            return 0

        return MAT if resultat.winner == chess.BLACK else -MAT

    if profondeur <= 0:
        return evaluer(board)

    maximiser = board.turn == chess.BLACK
    meilleur = -MAT if maximiser else MAT

    for coup in board.legal_moves:
        board.push(coup)

        try:
            score = minimax(board, profondeur - 1, alpha, beta)
        finally:
            board.pop()

        if maximiser:
            meilleur = max(meilleur, score)
            alpha = max(alpha, meilleur)
        else:
            meilleur = min(meilleur, score)
            beta = min(beta, meilleur)

        if alpha >= beta:
            break

    return meilleur


def choisir_coup(board: chess.Board, profondeur: int = 0) -> chess.Move | None:

    if profondeur not in range(4):
        raise ValueError("Niveau invalide.")

    if board.is_game_over():
        return None

    coups = list(board.legal_moves)

    if profondeur == 0:
        return random.choice(coups)

    copie = board.copy()
    scores = {}

    for coup in coups:
        copie.push(coup)
        scores[coup] = minimax(copie, profondeur - 1)
        copie.pop()

    if board.turn == chess.BLACK:
        meilleur = max(scores.values())
    else:
        meilleur = min(scores.values())

    return random.choice([c for c in coups if scores[c] == meilleur])
