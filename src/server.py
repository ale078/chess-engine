"""API HTTP y servidor web para jugar contra el motor."""

import os

import chess
from flask import Flask, jsonify, request, send_from_directory

from search import get_best_move

GUI_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'gui'))
app = Flask(__name__, static_folder=GUI_PATH, static_url_path='/static')


def load_board(data):
    if not isinstance(data, dict):
        return None, (jsonify({'error': 'El cuerpo debe ser un objeto JSON.'}), 400)

    fen = data.get('fen')
    if not isinstance(fen, str) or not fen:
        return None, (jsonify({'error': 'Falta una posición FEN válida.'}), 400)

    try:
        board = chess.Board(fen)
    except ValueError:
        return None, (jsonify({'error': 'La posición FEN no es válida.'}), 400)

    if not board.is_valid():
        return None, (jsonify({'error': 'La posición de ajedrez no es válida.'}), 400)
    return board, None


def position_response(board, san=None, move=None):
    return jsonify({
        'fen': board.fen(),
        'san': san,
        'move': move,
        'turn': 'w' if board.turn == chess.WHITE else 'b',
        'check': board.is_check(),
        'game_over': board.is_game_over(),
        'result': board.result(),
    })


@app.route('/')
def index():
    return send_from_directory(GUI_PATH, 'index.html')


@app.route('/move', methods=['POST'])
def play_move():
    data = request.get_json(silent=True)
    board, error = load_board(data)
    if error:
        return error

    move_uci = data.get('move')
    if not isinstance(move_uci, str):
        return jsonify({'error': 'Falta la jugada en formato UCI.'}), 400

    try:
        move = chess.Move.from_uci(move_uci)
    except ValueError:
        return jsonify({'error': 'La jugada UCI no es válida.'}), 400

    if move not in board.legal_moves:
        return jsonify({'error': 'Movimiento ilegal.'}), 400

    san = board.san(move)
    board.push(move)
    return position_response(board, san, move.uci())


@app.route('/bestmove', methods=['POST'])
def best_move():
    board, error = load_board(request.get_json(silent=True))
    if error:
        return error
    if board.is_game_over():
        return jsonify({'error': 'La partida ya terminó.'}), 400

    move = get_best_move(board, depth=3)
    if move is None:
        return jsonify({'error': 'El motor no encontró una jugada legal.'}), 500

    san = board.san(move)
    board.push(move)
    return position_response(board, san, move.uci())


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
