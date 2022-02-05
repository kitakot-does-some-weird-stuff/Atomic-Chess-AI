import random
from .config import aiDepth

Depth = aiDepth

values = {'P': 100, 'N': 400, 'B': 300, 'R': 500, 'Q': 900, 'K': 99999}

def findRandomMove(board, validMoves):
    if len(validMoves) != 0:
      return validMoves[random.randint(0, len(validMoves)-1)]

def findBestMove(board, validMoves): #todo: add transpositions
    global nextMove
    nextMove = None
    random.shuffle(validMoves)
    search(Depth, board, -999999, 999999, validMoves)
    return nextMove

def evaluate(board):
    material = 0
    for i in board.piece_map():
        piece = str(board.piece_map()[i])
        material += (1 if str.isupper(piece) else -1) * values[str.upper(piece)]
        turnMulti = 1 if board.turn else -1
    return material * turnMulti

def search(depth, board, alpha, beta, validMoves):
    global nextMove
    if depth == 0:
        return evaluate(board)

    if len(validMoves) == 0:
        if board.is_check() or board.is_variant_loss():
            return -999999
        return 0

    maxScore = -999999 
    for m in validMoves:
        board.push(m)
        validMoves = list(board.legal_moves)
        random.shuffle(validMoves)
        eval = -search(depth-1, board, -beta, -alpha, validMoves)
        if eval > maxScore:
            maxScore = eval
            if depth == Depth:
                nextMove = m
        board.pop()
        if eval >= beta:
            return beta
        if eval > alpha:
            alpha = eval
    return alpha