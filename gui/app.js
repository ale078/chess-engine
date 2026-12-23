document.addEventListener('DOMContentLoaded', () => {
    // Elementos de la página que se actualizan durante la partida.
    const boardElement = document.getElementById('board');
    const statusElement = document.getElementById('status');
    const resetButton = document.getElementById('reset-button');
    const undoButton = document.getElementById('undo-button');
    // FEN inicial: describe las piezas, el turno y otros datos de la posición.
    const startFen = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
    const symbols = {
        K: '♔', Q: '♕', R: '♖', B: '♗', N: '♘', P: '♙',
        k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟'
    };

    // Estado de la partida. La API valida y devuelve la posición FEN después de cada jugada.
    let fen = startFen;
    // Casilla seleccionada en notación algebraica (por ejemplo, "e2").
    let selected = null;
    // Guarda la posición anterior a cada jugada humana para deshacer el turno completo.
    let history = [];
    // Mientras la API responde, se bloquean las casillas y los controles.
    let busy = false;
    // Permite descartar respuestas antiguas si la partida se reinicia o se deshace.
    let requestId = 0;

    /**
     * Convierte la parte de piezas de un FEN en una matriz de 8 filas por 8 columnas.
     * Las letras son piezas y los dígitos representan casillas vacías consecutivas.
     */
    function boardFromFen(position) {
        return position.split(' ')[0].split('/').map((rank) => {
            const squares = [];
            for (const char of rank) {
                if (/\d/.test(char)) {
                    for (let count = Number(char); count > 0; count--) squares.push(null);
                } else {
                    squares.push(char);
                }
            }
            return squares;
        });
    }

    /**
     * Vuelve a dibujar el tablero desde el FEN actual y sincroniza los controles.
     * El índice [0][0] representa a8; las columnas van de a a h.
     */
    function render() {
        const squares = boardFromFen(fen);
        boardElement.replaceChildren();

        squares.forEach((rank, row) => rank.forEach((piece, col) => {
            const square = document.createElement('button');
            const algebraic = `${String.fromCharCode(97 + col)}${8 - row}`;
            square.type = 'button';
            square.className = `square ${(row + col) % 2 === 0 ? 'light' : 'dark'}`;
            square.setAttribute('aria-label', `${algebraic}${piece ? `, ${piece}` : ''}`);
            square.disabled = busy;
            if (selected === algebraic) square.classList.add('selected');
            if (piece) {
                const colorClass = piece === piece.toUpperCase() ? 'white-piece' : 'black-piece';
                square.innerHTML = `<span class="${colorClass}" aria-hidden="true">${symbols[piece]}</span>`;
            }
            square.addEventListener('click', () => handleSquareClick(algebraic, piece));
            boardElement.appendChild(square);
        }));

        undoButton.disabled = busy || history.length === 0;
        resetButton.disabled = busy;
    }

    /** Actualiza el mensaje visible; `state` sirve para aplicar estilos como jaque o error. */
    function setStatus(message, state) {
        statusElement.textContent = message;
        statusElement.dataset.state = state || '';
    }

    /** Muestra el turno, el jaque o el resultado usando los datos que devuelve el servidor. */
    function describePosition(position) {
        if (position.game_over) {
            const result = position.result === '1-0'
                ? 'Jaque mate. ¡Ganan las blancas!'
                : position.result === '0-1'
                    ? 'Jaque mate. Ganan las negras.'
                    : 'Partida tablas.';
            setStatus(result);
            return;
        }
        const turn = position.turn === 'w' ? 'blancas' : 'negras';
        setStatus(position.check ? `Jaque. Juegan ${turn}.` : `Juegan ${turn}.`, position.check ? 'check' : '');
    }

    /**
     * Envía una posición al servidor y devuelve el JSON de respuesta.
     * Las respuestas HTTP de error se convierten en excepciones para mostrarlas en la interfaz.
     */
    async function postPosition(endpoint, body) {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'No se pudo completar la jugada.');
        return result;
    }

    /**
     * Juega desde `from` hasta `to`, y luego solicita la respuesta del motor.
     * Las casillas se envían en UCI (por ejemplo, "e2e4"); los peones promocionan a dama.
     */
    async function makeHumanMove(from, to) {
        const id = ++requestId;
        busy = true;
        selected = null;
        render();
        try {
            // La fila del tablero va de arriba abajo; la fila algebraica va de 8 a 1.
            const movingPiece = boardFromFen(fen)[8 - Number(from[1])][from.charCodeAt(0) - 97];
            const promotes = movingPiece === 'P' && (to[1] === '8' || to[1] === '1');
            const move = `${from}${to}${promotes ? 'q' : ''}`;
            const humanPosition = await postPosition('/move', { fen, move });
            // Ignora una respuesta tardía si el usuario ya cambió la partida.
            if (id !== requestId) return;
            history.push(fen);
            fen = humanPosition.fen;
            describePosition(humanPosition);
            if (!humanPosition.game_over) {
                setStatus('El motor está pensando…');
                const enginePosition = await postPosition('/bestmove', { fen });
                if (id !== requestId) return;
                fen = enginePosition.fen;
                describePosition(enginePosition);
            }
        } catch (error) {
            if (id === requestId) setStatus(error.message, 'error');
        } finally {
            if (id === requestId) {
                busy = false;
                render();
            }
        }
    }

    /**
     * Primer clic selecciona una pieza blanca; el siguiente intenta moverla.
     * El servidor determina si el movimiento es legal.
     */
    function handleSquareClick(square, piece) {
        if (busy) return;
        const turn = fen.split(' ')[1];
        const isWhitePiece = piece && piece === piece.toUpperCase();
        if (selected) {
            if (isWhitePiece && turn === 'w') {
                selected = square;
                render();
                return;
            }
            makeHumanMove(selected, square);
        } else if (turn === 'w' && isWhitePiece) {
            selected = square;
            setStatus(`Pieza seleccionada: ${square}`);
            render();
        }
    }

    /** Empieza una partida nueva e invalida cualquier solicitud que siga en curso. */
    function resetGame() {
        requestId++;
        busy = false;
        history = [];
        selected = null;
        fen = startFen;
        setStatus('Juegan blancas.');
        render();
    }

    /** Restaura la posición anterior al último turno humano y la respuesta del motor. */
    function undoMove() {
        if (busy || history.length === 0) return;
        requestId++;
        fen = history.pop();
        selected = null;
        setStatus('Juegan blancas.');
        render();
    }

    resetButton.addEventListener('click', resetGame);
    undoButton.addEventListener('click', undoMove);
    setStatus('Juegan blancas.');
    render();
});
