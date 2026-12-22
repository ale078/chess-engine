import os
import sys
import unittest

import chess

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from server import app


class ChessApiTests(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_homepage_is_served(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Ajedrez', response.data)
        self.assertIn(b'/static/style.css', response.data)
        self.assertIn(b'/static/app.js', response.data)
        response.close()

    def test_static_assets_are_served(self):
        for path, content in (
            ('/static/style.css', b'#board'),
            ('/static/app.js', b'DOMContentLoaded'),
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn(content, response.data)
                response.close()

    def test_legal_move_returns_updated_position(self):
        response = self.client.post('/move', json={
            'fen': chess.STARTING_FEN,
            'move': 'e2e4',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['move'], 'e2e4')
        self.assertEqual(response.json['san'], 'e4')
        self.assertEqual(response.json['turn'], 'b')

    def test_illegal_move_is_rejected(self):
        response = self.client.post('/move', json={
            'fen': chess.STARTING_FEN,
            'move': 'e2e5',
        })

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json)

    def test_invalid_fen_is_rejected(self):
        response = self.client.post('/bestmove', json={'fen': 'not a fen'})

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json)

    def test_engine_responds_with_legal_move(self):
        response = self.client.post('/bestmove', json={'fen': chess.STARTING_FEN})

        self.assertEqual(response.status_code, 200)
        self.assertIn(response.json['move'], [move.uci() for move in chess.Board().legal_moves])
        self.assertEqual(response.json['turn'], 'b')

    def test_engine_rejects_finished_game(self):
        board = chess.Board('7k/6Q1/6K1/8/8/8/8/8 b - - 0 1')
        response = self.client.post('/bestmove', json={'fen': board.fen()})

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json)


if __name__ == '__main__':
    unittest.main()
