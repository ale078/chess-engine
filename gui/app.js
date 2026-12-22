document.addEventListener('DOMContentLoaded', () => {
    const boardElement = document.getElementById('board');
    const statusElement = document.getElementById('status');
    const resetButton = document.getElementById('reset-button');
    const undoButton = document.getElementById('undo-button');
    const startFen = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
    const symbols = {
        K: '♔', Q: '♕', R: '♖', B: '♗', N: '♘', P: '♙',
        k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟'
    };

    let fen = startFen;
    let selected = null;
    let history = [];
    let busy = false;
    let requestId = 0;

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

    function setStatus(message, state) {
        statusElement.textContent = message;
        statusElement.dataset.state = state || '';
    }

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

    async function makeHumanMove(from, to) {
        const id = ++requestId;
        busy = true;
        selected = null;
        render();
        try {
            const movingPiece = boardFromFen(fen)[8 - Number(from[1])][from.charCodeAt(0) - 97];
            const promotes = movingPiece === 'P' && (to[1] === '8' || to[1] === '1');
            const move = `${from}${to}${promotes ? 'q' : ''}`;
            const humanPosition = await postPosition('/move', { fen, move });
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

    function resetGame() {
        requestId++;
        busy = false;
        history = [];
        selected = null;
        fen = startFen;
        setStatus('Juegan blancas.');
        render();
    }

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
