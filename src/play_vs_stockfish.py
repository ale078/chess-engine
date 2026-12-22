"""
Script para jugar tu motor contra Stockfish.

Ejecuta:
    python src/play_vs_stockfish.py
"""

import chess
import chess.engine
from search import get_best_move

def play_vs_stockfish():
    board = chess.Board()

    # Conectar a Stockfish (ajusta la ruta si es necesario)
    stockfish = chess.engine.SimpleEngine.popen_uci("./stockfish")

    print("=== Tu motor (blancas) vs Stockfish (negras) ===\n")
    print(board)

    while not board.is_game_over():
        if board.turn == chess.WHITE:
            # Tu motor
            print("\nTu motor está pensando...")
            move = get_best_move(board, depth=4)
            board.push(move)
            print(f"Tu motor juega: {move}")
        else:
            # Stockfish
            result = stockfish.play(board, chess.engine.Limit(time=1.0))
            board.push(result.move)
            print(f"Stockfish juega: {result.move}")

        print("\n" + str(board))

    print("\n=== Fin del juego ===")
    print("Resultado:", board.result())

    stockfish.quit()


if __name__ == "__main__":
    play_vs_stockfish()