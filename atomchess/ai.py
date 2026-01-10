import random
from .config import aiDepth

class AI:
    def __init__(self):
        self.depth = aiDepth
        self.values = {'P': 100, 'N': 400, 'B': 300, 'R': 500, 'Q': 900, 'K': 99999}
        self.nextMove = None
        self.transpositionTable = {}

    def findRandomMove(self, board, validMoves):
        if len(validMoves) != 0:
            return validMoves[random.randint(0, len(validMoves)-1)]

    def findBestMove(self, board, validMoves):
        self.nextMove = None
        self.transpositionTable = {}
        random.shuffle(validMoves)
        self.search(self.depth, board, -999999, 999999, validMoves)
        return self.nextMove

    def evaluate(self, board):
        board_hash = hash(board.board_fen())
        if board_hash in self.transpositionTable:
            print(board.board_fen(), self.transpositionTable[board_hash])
            return self.transpositionTable[board_hash]
        
        material = 0
        for square, piece in board.piece_map().items():
            sign = 1 if piece.color else -1
            material += sign * self.values[piece.symbol().upper()]
        turn_multiplier = 1 if board.turn else -1
        
        score = material * turn_multiplier
        self.transpositionTable[board_hash] = score
        return score

    def search(self, depth, board, alpha, beta, validMoves):
        if depth == 0:
            return self.evaluate(board)

        if len(validMoves) == 0:
            if board.is_check() or board.is_variant_loss():
                return -999999
            return 0

        maxScore = -999999
        for m in validMoves:
            board.push(m)
            nextValidMoves = list(board.legal_moves)
            eval = -self.search(depth-1, board, -beta, -alpha, nextValidMoves)
            if eval > maxScore:
                maxScore = eval
                if depth == self.depth:
                    self.nextMove = m
            board.pop()
            if eval >= beta:
                return beta
            if eval > alpha:
                alpha = eval
        return alpha
