import random
from .config import aiDepth

pieceScore = {'K': 99999, 'Q': 900, 'R': 500, 'B': 300, 'N': 300, 'p': 100}
checkmate = 99999
stalemate = 0
Depth = aiDepth
'''
random move ai
'''

def findRandomMove(validMoves):
	return validMoves[random.randint(0, len(validMoves)-1)]

'''
not random move ai (2 depth minimax)
'''
def findBestMoveMiniMaxNoRecusrion(gs, validMoves):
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
'''
multiple depth algorithm
'''
def findBestMove(gs, validMoves):
	global nextMove
	nextMove = None
	random.shuffle(validMoves)
	findMoveNegaMaxAlphaBeta(gs, validMoves, Depth, -checkmate, checkmate, 1 if gs.whiteToMove else -1)
	return nextMove

def findMoveMiniMax(gs, validMoves, depth, whiteToMove):
	global nextMove
	if depth == 0:
		return scoreMaterial(gs.board)
	random.shuffle(validMoves)
	if whiteToMove:
		maxScore = -checkmate
		for move in validMoves:
			gs.makeMove(move)
			nextMoves = gs.getValidMoves()
			score = findMoveMiniMax(gs, nextMoves, depth-1, False)
			if score > maxScore:
				maxScore = score
				if depth == Depth:
					nextMove = move
			gs.undoMove()
		return maxScore

	else:
		minScore = checkmate
		for move in validMoves:
			gs.makeMove(move)
			nextMoves = gs.getValidMoves()
			score = findMoveMiniMax(gs, nextMoves, depth-1, True)
			if score < minScore:
				minScore = score
				if depth == Depth:
					nextMove = move
			gs.undoMove()
		return minScore

def findMoveNegaMax(gs, validMoves, depth, turnMulti):
	global nextMove
	if depth == 0:
		return turnMulti * scoreBoard(gs)
	maxScore = -checkmate
	for move in validMoves:
		gs.makeMove(move)
		nextMoves = gs.getValidMoves()
		score = -findMoveNegaMax(gs, nextMoves, depth-1, -turnMulti)
		if score > maxScore:
			maxScore = score
			if depth == Depth:
				nextMove = move
		gs.undoMove()
	return maxScore

def findMoveNegaMaxAlphaBeta(gs, validMoves, depth, alpha, beta, turnMulti):
	global nextMove
	if depth == 0:
		return turnMulti * scoreBoard(gs)
	maxScore = -checkmate
	for move in validMoves:
		gs.makeMove(move)
		nextMoves = gs.getValidMoves()
		score = -findMoveNegaMaxAlphaBeta(gs, nextMoves, depth-1, -beta, -alpha, -turnMulti)
		if score > maxScore:
			maxScore = score
			if depth == Depth:
				nextMove = move
		gs.undoMove()
		if maxScore > alpha:
			alpha = maxScore
		if alpha >= beta:
			break
	return maxScore	

'''
advanced eval
'''
def scoreBoard(gs):
	if gs.checkmate:
		if gs.whiteToMove:
			return -checkmate
		else:
			return checkmate
	elif gs.stalemate:
		return stalemate
	score = 0
	for row in gs.board:
		for square in row:
			if square[0] == 'w':
				score += pieceScore[square[1]]
			elif square[0] == 'b':
				score -= pieceScore[square[1]]

	return score	
'''
dumb eval
'''
def scoreMaterial(board):
	score = 0
	for row in board:
		for square in row:
			if square[0] == 'w':
				score += pieceScore[square[1]]
			elif square[0] == 'b':
				score -= pieceScore[square[1]]

	return score			