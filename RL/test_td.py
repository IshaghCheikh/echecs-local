import random
import unittest
import chess
from .td import ALPHA, GAMMA, choose, update


class TestTD(unittest.TestCase):
    def test_terminal(self):
        w = [0.2]
        error = update(w, [1], 1, None)
        self.assertAlmostEqual(error, .8)
        self.assertAlmostEqual(w[0], .2 + ALPHA * .8)

    def test_bootstrap(self):
        w = [.1, .5]
        error = update(w, [2, 0], 0, [2, 1])
        self.assertAlmostEqual(error, GAMMA * .7 - .2)
        self.assertAlmostEqual(w[0], .1 + 2 * ALPHA * error)
        self.assertEqual(w[1], .5)

    def test_mate_both_colors(self):
        board = chess.Board()
        for uci in ('f2f3', 'e7e5', 'g2g4'):
            board.push_uci(uci)
        for position in (board, board.mirror()):
            position.push(choose(position, [0.] * 7, random.Random(0)))
            self.assertTrue(position.is_checkmate())
