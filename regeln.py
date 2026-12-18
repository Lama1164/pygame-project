import chess


def is_legal_move(board, start, end):
    zug = chess.Move(start, end)
    if zug in board.legal_moves:
        return True
    # Bauer auf der letzten Reihe: als Dame-Umwandlung pruefen
    zug = chess.Move(start, end, promotion=chess.QUEEN)
    if zug in board.legal_moves:
        return True
    return False


def make_move(board, start, end):
    if chess.Move(start, end) in board.legal_moves:
        board.push(chess.Move(start, end))
        return True
    if chess.Move(start, end, promotion=chess.QUEEN) in board.legal_moves:
        board.push(chess.Move(start, end, promotion=chess.QUEEN))
        return True
    return False


def spielende(board):
    if board.is_checkmate():
        return "Schachmatt"
    if board.is_stalemate():
        return "Patt"
    if board.is_game_over():
        return "Remis"
    return "weiter"
