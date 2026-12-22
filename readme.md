# Chess Engine — v1.0.1

Motor de ajedrez local con búsqueda minimax y poda alpha-beta. La interfaz web permite jugar con blancas contra el motor, deshacer el turno completo o iniciar una partida nueva. Las reglas y los movimientos legales se validan con `python-chess`.

## Requisitos

- Python 3.9 o posterior
- Dependencias de `requirements.txt`

## Instalación y uso

Desde la carpeta del proyecto:

```powershell
python -m pip install -r requirements.txt
python src/server.py
```

Abre <http://127.0.0.1:5000> en el navegador. Selecciona una pieza blanca y luego su casilla de destino. La promoción de peones se realiza a dama.

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

## Alcance de esta versión

- Partidas legales contra el motor, incluida la detección del final de partida.
- Búsqueda minimax con poda alpha-beta y evaluación material.
- Reinicio y deshacer un turno completo.
- Interfaz adaptable a escritorio y móvil.

Esta versión no implementa protocolo UCI ni integra Stockfish en la interfaz.
