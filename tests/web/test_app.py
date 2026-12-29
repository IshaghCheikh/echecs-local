import unittest
from unittest.mock import patch

import chess
from src.web.app import app, partie


class TestWeb(unittest.TestCase):
    def setUp(self) -> None:
        partie.nouvelle_partie()
        self.client = app.test_client()

    def test_accueil(self) -> None:
        reponse = self.client.get("/")
        html = reponse.get_data(as_text=True)

        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(html.count("<td "), 64)
        self.assertIn("Aux blancs de jouer.", html)
        self.assertNotIn('class="dernier"', html)

    def test_erreurs(self) -> None:
        for coup, message in [("", "Format invalide"), ("abcd", "Format invalide"), ("e2e5", "Coup illégal")]:

            with self.subTest(coup=coup):
                reponse = self.client.post("/", data={"coup": coup}, follow_redirects=True)

                self.assertIn(message, reponse.get_data(as_text=True))
                self.assertEqual(partie.board.fen(), chess.STARTING_FEN)

    def test_coup_et_actualisation(self) -> None:
        reponse_bot = chess.Move.from_uci("e7e5")

        with patch("src.jeu.partie.choisir_coup", return_value=reponse_bot):
            reponse = self.client.post(
                "/",
                data={"coup": "e2e4"},
                follow_redirects=True
            )

        self.assertEqual(reponse.request.method, "GET")
        self.assertEqual(partie.board.ply(), 2)

        html = reponse.get_data(as_text=True)
        self.assertEqual(html.count('class="dernier"'), 2)

        position = partie.board.fen()

        self.assertEqual(self.client.get("/").data, reponse.data)
        self.assertEqual(partie.board.fen(), position)

    def test_abandon(self) -> None:
        reponse = self.client.post(
            "/abandonner",
            follow_redirects=True
        )

        html = reponse.get_data(as_text=True)

        self.assertIn("Abandon. Les noirs gagnent.", html)
        self.assertEqual(html.count("disabled"), 3)

    def test_nouvelle_partie(self) -> None:
        partie.board.push_uci("e2e4")
        partie.abandonner()

        reponse = self.client.post(
            "/nouvelle_partie",
            follow_redirects=True
        )

        html = reponse.get_data(as_text=True)

        self.assertEqual(partie.board.fen(), chess.STARTING_FEN)
        self.assertIn("Aux blancs de jouer.", html)
        self.assertNotIn("disabled", html)
        self.assertNotIn('class="dernier"', html)