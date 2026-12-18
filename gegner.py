import chess
import requests
import random


def stockfish_move(board):
    tiefe = random.randint(6, 12)
    try:
        antwort = requests.post("https://chess-api.com/v1",
                                json={"fen": board.fen(), "depth": tiefe}, timeout=10)
        zug = antwort.json()["move"]
        board.push_uci(zug)
    except Exception:
        # Server nicht erreichbar: zufaelliger erlaubter Zug, damit das Spiel weiterlaeuft
        board.push(random.choice(list(board.legal_moves)))
