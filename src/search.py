"""Búsqueda minimax con poda alpha-beta y evaluación material."""

import time
from typing import Optional

import chess

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000,
}


def evaluate(board: chess.Board) -> int:
    """Evalúa la posición desde el punto de vista de las blancas."""
    if board.is_checkmate():
        return -20000 if board.turn == chess.WHITE else 20000
    if board.is_game_over():
        return 0

    score = 0
    for piece_type, value in PIECE_VALUES.items():
        score += len(board.pieces(piece_type, chess.WHITE)) * value
        score -= len(board.pieces(piece_type, chess.BLACK)) * value
    return score


def minimax(board: chess.Board, depth: int, alpha: int, beta: int, maximizing: bool) -> int:
    """Busca la puntuación minimax con poda alpha-beta."""
    if depth == 0 or board.is_game_over():
        return evaluate(board)

    if maximizing:
        best_eval = -999999
        for move in board.legal_moves:
            board.push(move)
            eval_score = minimax(board, depth - 1, alpha, beta, False)
            board.pop()
            best_eval = max(best_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return best_eval

    best_eval = 999999
    for move in board.legal_moves:
        board.push(move)
        eval_score = minimax(board, depth - 1, alpha, beta, True)
        board.pop()
        best_eval = min(best_eval, eval_score)
        beta = min(beta, eval_score)
        if beta <= alpha:
            break
    return best_eval


def get_best_move(board: chess.Board, depth: int = 4) -> Optional[chess.Move]:
    """Devuelve la mejor jugada para el jugador al turno, o None si terminó."""
    if depth < 1:
        raise ValueError("La profundidad debe ser al menos 1.")
    if board.is_game_over():
        return None

    maximizing = board.turn == chess.WHITE
    best_move = None
    best_value = -999999 if maximizing else 999999
    alpha, beta = -999999, 999999

    for move in board.legal_moves:
        board.push(move)
        value = minimax(board, depth - 1, alpha, beta, not maximizing)
        board.pop()

        if (maximizing and value > best_value) or (not maximizing and value < best_value):
            best_value = value
            best_move = move
        if maximizing:
            alpha = max(alpha, value)
        else:
            beta = min(beta, value)

    return best_move


if __name__ == "__main__":
    board = chess.Board()
    print("Posición inicial")
    print(board)

    start = time.perf_counter()
    move = get_best_move(board, depth=4)
    elapsed = time.perf_counter() - start

    print(f"\nMejor jugada encontrada: {move}")
    print(f"Tiempo: {elapsed:.2f} segundos")
