import unittest

import chess
from src.jeu.bot import choisir_coup


class TestBot(unittest.TestCase):
    def test_coup_legal(self) -> None:
        board = chess.Board()
        board.push_uci("e2e4")

        self.assertIn(choisir_coup(board), board.legal_moves)

    def test_partie_terminee(self) -> None:
        board = chess.Board("7k/5K2/6Q1/8/8/8/8/8 b - - 0 1")

        self.assertIsNone(choisir_coup(board))

    def test_position_inchangee(self) -> None:
        board = chess.Board()
        board.push_uci("e2e4")

        avant = board.fen()

        choisir_coup(board)

        self.assertEqual(board.fen(), avant)