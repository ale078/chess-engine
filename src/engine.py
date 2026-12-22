"""
Fase 2 + UCI básico

Este archivo une todo lo que tenemos hasta ahora.
Permite jugar contra el motor desde la terminal.
"""

import chess
import sys
from search import get_best_move


def play_game():
    """Juega una partida completa contra el motor."""
    board = chess.Board()
    print("¡Partida iniciada! Tú juegas con las blancas.")
    print(board)

    while not board.is_game_over():
        # Turno del humano
        if board.turn == chess.WHITE:
            move_str = input("\nTu movimiento (ej: e2e4): ").strip()
            try:
                move = chess.Move.from_uci(move_str)
                if move in board.legal_moves:
                    board.push(move)
                else:
                    print("Movimiento ilegal. Intenta de nuevo.")
                    continue
            except:
                print("Formato inválido. Usa UCI (e2e4, g1f3, etc.)")
                continue
        else:
            # Turno del motor
            print("\nEl motor está pensando...")
            move = get_best_move(board, depth=4)
            board.push(move)
            print(f"El motor juega: {move}")

        print("\n" + str(board))

    print("\n=== Fin del juego ===")
    print(board.result())


if __name__ == "__main__":
    play_game()