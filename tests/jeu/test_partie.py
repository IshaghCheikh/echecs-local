import unittest
from unittest.mock import patch

import chess
from src.jeu.partie import Partie


class TestPartie(unittest.TestCase):
    def setUp(self) -> None:
        self.partie = Partie()

    def test_position_initiale(self) -> None:
        self.assertEqual(self.partie.board.fen(), chess.STARTING_FEN)
        self.assertFalse(self.partie.terminee())

    def test_coup_legal(self) -> None:
        blanc = chess.Move.from_uci("e2e4")
        noir = chess.Move.from_uci("e7e5")

        with patch("src.jeu.partie.choisir_coup", return_value=noir):
            reponse = self.partie.jouer_coup("e2e4")

        self.assertEqual(reponse, noir)
        self.assertEqual(self.partie.board.move_stack, [blanc, noir])
        self.assertEqual(self.partie.board.turn, chess.WHITE)

    def test_coup_illegal(self) -> None:
        with self.assertRaisesRegex(ValueError, "Coup illégal"):
            self.partie.jouer_coup("e2e5")

        self.assertEqual(self.partie.board.fen(), chess.STARTING_FEN)

    def test_format_invalide(self) -> None:
        for coup in ["", "abcd", "e2"]:
            with self.subTest(coup=coup):
                with self.assertRaisesRegex(ValueError, "Format invalide"):
                    self.partie.jouer_coup(coup)

                self.assertEqual(self.partie.board.fen(), chess.STARTING_FEN)

    def test_echec_et_mat(self) -> None:
        self.partie.board = chess.Board("7k/8/5KQ1/8/8/8/8/8 w - - 0 1")

        with patch("src.jeu.partie.choisir_coup") as choisir:
            reponse = self.partie.jouer_coup("g6g7")

        choisir.assert_not_called()
        self.assertIsNone(reponse)
        self.assertTrue(self.partie.terminee())
        self.assertEqual(self.partie.statut_partie(), "Échec et mat. Les blancs gagnent.")

    def test_pat(self) -> None:
        self.partie.board = chess.Board("7k/5K2/6Q1/8/8/8/8/8 b - - 0 1")

        self.assertTrue(self.partie.terminee())
        self.assertEqual(self.partie.statut_partie(), "Pat.")

    def test_promotion(self) -> None:
        self.partie.board = chess.Board("8/4P3/8/7k/8/8/8/K7 w - - 0 1")

        with patch.object(self.partie, "jouer_bot", return_value=None):
            self.partie.jouer_coup("e7e8q")

        dame = chess.Piece(chess.QUEEN, chess.WHITE)

        self.assertEqual(self.partie.board.piece_at(chess.E8), dame)
        self.assertIsNone(self.partie.board.piece_at(chess.E7))

    def test_abandon(self) -> None:
        self.partie.abandonner()

        self.assertTrue(self.partie.terminee())
        self.assertEqual(self.partie.statut_partie(), "Abandon. Les noirs gagnent.")

        with self.assertRaisesRegex(ValueError, "La partie est terminée"):
            self.partie.jouer_coup("e2e4")

    def test_nouvelle_partie(self) -> None:
        self.partie.board.push_uci("e2e4")
        self.partie.abandonner()

        self.partie.nouvelle_partie()

        self.assertEqual(self.partie.board.fen(), chess.STARTING_FEN)
        self.assertFalse(self.partie.terminee())
        self.assertEqual(self.partie.board.move_stack, [])