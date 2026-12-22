"""
Módulo de Perft para el Proyecto 12 - Chess Engine

Este módulo sirve para verificar que la generación de movimientos de nuestro motor
es correcta. "Perft" (Performance Test) cuenta cuántas posiciones legales se pueden
alcanzar desde una posición inicial a diferentes profundidades.

Objetivo de esta fase:
- Usar python-chess como ayuda para generar movimientos legales
- Calcular el número de posiciones a profundidad 1, 2, 3, 4, 5 y 6
- Pasar las pruebas estándar de perft (las mismas que usan todos los motores serios)
"""

import chess
import time


def perft(board: chess.Board, depth: int) -> int:
    """
    Calcula el número de posiciones alcanzables desde la posición actual
    del tablero a una profundidad determinada.

    Args:
        board: Objeto chess.Board de python-chess (representa el estado actual)
        depth: Profundidad de búsqueda (número de medias jugadas)

    Returns:
        Número total de posiciones legales alcanzables a esa profundidad

    Cómo funciona:
        - Si depth == 0 → ya no hay más jugadas que hacer → cuenta 1 posición
        - Si no → prueba todos los movimientos legales, hace la jugada, cuenta
          las posiciones de la siguiente profundidad y luego deshace la jugada
    """
    if depth == 0:
        return 1

    nodes = 0
    for move in board.legal_moves:
        board.push(move)                    # Hace la jugada
        nodes += perft(board, depth - 1)    # Cuenta posiciones más profundas
        board.pop()                         # Deshace la jugada
    return nodes


def test_perft():
    """
    Ejecuta las pruebas estándar de perft con posiciones conocidas.

    Las posiciones y los números esperados son estándar en la comunidad de ajedrez.
    Si tu motor genera los mismos números, entonces la generación de movimientos es correcta.
    """
    # Lista de posiciones de prueba + resultados esperados a distintas profundidades
    positions = [
        # Posición inicial estándar
        ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
         [20, 400, 8902, 197281, 4865609, 119060324]),

        # Posición "Kiwipete" (más complicada)
        ("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -",
         [48, 20379, 97862, 4085603, 0, 0]),
    ]

    for fen, expected in positions:
        board = chess.Board(fen)
        print(f"\n=== Posición: {fen[:40]}... ===")

        for d in range(1, min(7, len(expected) + 1)):
            if expected[d-1] == 0:
                continue

            start = time.time()
            nodes = perft(board, d)
            elapsed = time.time() - start

            status = "✓ CORRECTO" if nodes == expected[d-1] else "✗ ERROR"
            print(f"  depth {d}: {nodes:>10} (esperado {expected[d-1]:>10}) {status}  ({elapsed:.2f}s)")


if __name__ == "__main__":
    test_perft()