import random

pieceScore = {'K': 99999, 'Q': 900, 'R': 500, 'B': 300, 'N': 300, 'p': 100}
checkmate = 99999
stalemate = 0
'''
random move ai
'''

def findRandomMove(validMoves):
	return validMoves[random.randint(0, len(validMoves)-1)]

'''
not random move ai (minimax)
'''
def findBestMove(gs, validMoves):
	turnMulti = 1 if gs.whiteToMove else -1
	random.shuffle(validMoves)
	opponentMinMaxScore = checkmate
	bestPlayerMove = None
	for playerMove in validMoves:
		gs.makeMove(playerMove)
		opponentsMoves = gs.getValidMoves()
		if gs.stalemate:
			opponentMaxScore = stalemate
		elif gs.checkmate:
			opponentMaxScore = -checkmate
		else:
			opponentMaxScore = -checkmate
			for opponentsMove in opponentsMoves:
				gs.makeMove(opponentsMove)
				gs.getValidMoves()
				if gs.checkmate:
					score = checkmate
				elif gs.stalemate:
					score = 0
				else:		
					score = -turnMulti * scoreMaterial(gs.board)
				if score > opponentMaxScore:
					opponentMaxScore = score
				gs.undoMove()
		if opponentMinMaxScore > opponentMaxScore:
			opponentMinMaxScore = opponentMaxScore
			bestPlayerMove = playerMove			
		gs.undoMove()		
	return bestPlayerMove			

def scoreMaterial(board):
	score = 0
	for row in board:
		for square in row:
			if square[0] == 'w':
				score += pieceScore[square[1]]
			elif square[0] == 'b':
				score -= pieceScore[square[1]]

	return score			