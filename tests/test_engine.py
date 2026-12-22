import os
import sys
import unittest

import chess

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from search import evaluate, get_best_move


class SearchTests(unittest.TestCase):
    def test_engine_returns_legal_move_without_mutating_board(self):
        board = chess.Board()
        original_fen = board.fen()

        move = get_best_move(board, depth=2)

        self.assertIn(move, board.legal_moves)
        self.assertEqual(board.fen(), original_fen)

    def test_engine_finds_mate_in_one(self):
        board = chess.Board('7k/5Q2/6K1/8/8/8/8/8 w - - 0 1')

        move = get_best_move(board, depth=2)

        self.assertIsNotNone(move)
        board.push(move)
        self.assertTrue(board.is_checkmate())

    def test_terminal_position_has_no_move(self):
        board = chess.Board('7k/6Q1/6K1/8/8/8/8/8 b - - 0 1')

        self.assertTrue(board.is_game_over())
        self.assertIsNone(get_best_move(board))
        self.assertGreater(evaluate(board), 0)

    def test_depth_must_be_positive(self):
        with self.assertRaises(ValueError):
            get_best_move(chess.Board(), depth=0)


if __name__ == '__main__':
    unittest.main()
