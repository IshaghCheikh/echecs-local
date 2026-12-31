import unittest
from unittest.mock import patch

from .live import MODELS, app
from .td import choose


class LiveTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_versions(self):
        versions = self.client.get('/models').get_json()
        self.assertEqual(versions, sorted(MODELS))
        self.assertTrue({120, 5120, 10120}.issubset(versions))

    def test_players(self):
        for white, black in [(120, 5120), (10120, 320), (5120, 5120)]:
            data = dict(white=white, black=black, moves=[], advance=True)
            with patch('RL.live.choose', wraps=choose) as policy:
                for n in (white, black):
                    response = self.client.post('/position', json=data).get_json()
                    self.assertIs(policy.call_args.args[1], MODELS[n])
                    data['moves'].append(response['move'])

    def test_unknown_model(self):
        data = dict(white=121, black=120, moves=[], advance=True)
        self.assertEqual(self.client.post('/position', json=data).status_code, 400)
