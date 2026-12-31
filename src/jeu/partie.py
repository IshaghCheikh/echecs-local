import chess

from .bot import choisir_coup


class Partie:
    def __init__(self) -> None:
        self.nouvelle_partie()

    def nouvelle_partie(self, profondeur: int = 0) -> None:
        if profondeur not in range(4):
            raise ValueError("Niveau invalide.")

        self.profondeur = profondeur
        self.board = chess.Board()
        self.abandon = False

    def terminee(self) -> bool:
        return self.abandon or self.board.is_game_over()

    def jouer_coup(self, coup: str) -> chess.Move | None:
        """Joue le coup des blancs et renvoie la réponse du bot, s'il y en a une."""
        if self.terminee():
            raise ValueError("La partie est terminée.")
        if self.board.turn != chess.WHITE:
            raise ValueError("Ce n'est pas votre tour.")

        try:
            move = chess.Move.from_uci(coup.strip().lower())
        except ValueError:
            raise ValueError("Format invalide. Exemple : e2e4.") from None

        if move not in self.board.legal_moves:
            raise ValueError("Coup illégal.")

        self.board.push(move)
        return self.jouer_bot()

    def jouer_bot(self) -> chess.Move | None:
        if self.terminee() or self.board.turn != chess.BLACK:
            return None

        move = choisir_coup(self.board, self.profondeur)
        if move is not None:
            self.board.push(move)
        return move

    def abandonner(self) -> None:
        if not self.terminee():
            self.abandon = True

    def statut_partie(self) -> str:
        if self.abandon:
            return "Abandon. Les noirs gagnent."

        resultat = self.board.outcome()
        if resultat is not None:
            if resultat.winner is None:
                return "Pat." if self.board.is_stalemate() else "Partie nulle."
            gagnant = "blancs" if resultat.winner == chess.WHITE else "noirs"
            return f"Échec et mat. Les {gagnant} gagnent."

        tour = "blancs" if self.board.turn == chess.WHITE else "noirs"
        message = f"Aux {tour} de jouer."
        return "Échec ! " + message if self.board.is_check() else message

    def plateau(self) -> list[list[str]]:
        cases = []
        for rang in range(7, -1, -1):
            ligne = []
            for colonne in range(8):
                piece = self.board.piece_at(chess.square(colonne, rang))
                ligne.append(piece.unicode_symbol() if piece else "")
            cases.append(ligne)
        return cases
