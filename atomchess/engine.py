import pygame
from .constants import *

class GameState():
	def __init__(self):
		self.board = [
			["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"], #p = Pawn
			["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"], #R = Rook
			["--", "--", "--", "--", "--", "--", "--", "--"], #N = Knight
			["--", "--", "--", "--", "--", "--", "--", "--"], #B = Bishop
			["--", "--", "--", "--", "--", "--", "--", "--"], #Q = Queen
			["--", "--", "--", "--", "--", "--", "--", "--"], #K = King
			["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"], #w = White
			["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]] #b = Black
		self.moveFunctions = {'p': self.getPawnMoves, 'R': self.getRookMoves, 'N': self.getKnightMoves,
							  'B': self.getBishopMoves, 'Q': self.getQueenMoves, 'K': self.getKingMoves} 

		self.whiteToMove = True
		self.moveLog = []

	def boomCheck(self, row, col):
		self.rowStart = row-1
		self.rowEnd = row+1
		self.colStart = col-1
		self.colEnd = col+1
		if self.rowStart < 0:
			self.rowStart = 0
		if self.rowEnd > 7:
			self.rowEnd = 7
		if self.colStart < 0:
			self.colStart = 0
		if self.colEnd > 7:
			self.colEnd = 7 #checking if explosion is on the edge of the board

	def boom(self, row, col):
		self.boomCheck(row, col)
		for r in range(self.rowStart, self.rowEnd+1, 1):
			for c in range(self.colStart, self.colEnd+1, 1):
				if self.board[r][c] != "wp" and self.board[r][c] != "bp": 
					self.board[r][c] = "--" #EXPLOSIONS!!!

	def makeMove(self, move):
		if self.board[move.startRow][move.startCol] != "--":
			if self.board[move.endRow][move.endCol] != "--": #if you take any piece, everything but pawns nearby explodes
				self.boom(move.endRow, move.endCol)
				self.board[move.endRow][move.endCol] = "--"
			else:
				self.board[move.endRow][move.endCol] = move.pieceMoved #if not, just move the piece
			self.board[move.startRow][move.startCol] = "--"
			self.moveLog.append(move)
			self.whiteToMove = not self.whiteToMove

	def undoMove(self):
		if len(self.moveLog) != 0:
			move = self.moveLog.pop()
			self.board[move.startRow][move.startCol] = move.pieceMoved #move the moved piece back
			self.boomCheck(move.endRow, move.endCol)
			for r in range(self.rowStart, self.rowEnd+1, 1):
				for c in range(self.colStart, self.colEnd+1, 1):
					self.board[r][c] = move.piecesCaptured[r-self.rowStart][c-self.colStart] #return the taken/exploded pieces on the board
			self.whiteToMove = not self.whiteToMove

	def getValidMoves(self):
		return self.getAllPossibleMoves() #idc about checks yet

	def getAllPossibleMoves(self):
		moves = []
		for r in range(len(self.board)):
			for c in range(len(self.board[r])):
				turn = self.board[r][c][0]
				if (turn == 'w' and self.whiteToMove) or (turn == 'b' and not self.whiteToMove):
					piece = self.board[r][c][1]
					self.moveFunctions[piece](r, c, moves) #calling all piece type functions(will add the rest l8er)

		return moves

	def getPawnMoves(self, r, c, moves): #TODO: add promoting and en passant
		if self.whiteToMove: #white pawn moves
			if self.board[r-1][c] == '--': #1 sqare pawn advance
				moves.append(Move((r, c), (r-1, c), self.board))
				if r == 6 and self.board[r-2][c] == '--': #2 square pawn advance
					moves.append(Move((r,c), (r-2, c), self.board))
			if c-1 >= 0:
				if self.board[r-1][c-1][0] == 'b': #theres enemy to capture on the left
					moves.append(Move((r, c), (r-1, c-1), self.board))
			if c+1 <= 7:
				if self.board[r-1][c+1][0] == 'b': #same on the right
					moves.append(Move((r, c), (r-1, c+1), self.board))

		else: #black pawn moves
			if self.board[r+1][c] == '--': #1 sqare pawn advance
				moves.append(Move((r, c), (r+1, c), self.board))
				if r == 1 and self.board[r+2][c] == '--': #2 square pawn advance
					moves.append(Move((r,c), (r+2, c), self.board))
			if c-1 >= 0:
				if self.board[r+1][c-1][0] == 'w': #theres enemy to capture on the left
					moves.append(Move((r, c), (r+1, c-1), self.board))
			if c+1 <= 7:
				if self.board[r+1][c+1][0] == 'w': #same on the right
					moves.append(Move((r, c), (r+1, c+1), self.board))			

	def getRookMoves(self, r, c, moves):
		directions = ((-1, 0), (0, -1), (1, 0), (0, 1))
		enemyColor = 'b' if self.whiteToMove else 'w'
		for d in directions:
			for i in range(1, 8):
				endRow = r + d[0] * i
				endCol = c + d[1] * i
				if 0 <= endRow < 8 and 0 <= endCol < 8: #checking if piece goes off the board
					endPiece = self.board[endRow][endCol]
					if endPiece == '--': #empty tile (good)
						moves.append(Move((r, c), (endRow, endCol), self.board))
					elif endPiece[0] == enemyColor: #enemy piece (also good)
						moves.append(Move((r, c), (endRow, endCol), self.board))
						break
					else: #friendly piece (not good)
						break
				else: #off board
					break

	def getKnightMoves(self, r, c, moves):
		knightMoves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
		comradeColor = 'w' if self.whiteToMove else 'b'
		for m in knightMoves:
			endRow = r + m[0]
			endCol = c + m[1]
			if 0 <= endRow < 8 and 0 <= endCol < 8: #checking if piece goes off the board
				endPiece = self.board[endRow][endCol]
				if endPiece[0] != comradeColor: #not the same color (empty or enemy)
					moves.append(Move((r, c), (endRow, endCol), self.board))

		
	def getBishopMoves(self, r, c, moves):
		directions = ((-1, -1), (-1, 1), (1, -1), (1, 1))
		enemyColor = 'b' if self.whiteToMove else 'w'
		for d in directions:
			for i in range(1, 8):
				endRow = r + d[0] * i
				endCol = c + d[1] * i
				if 0 <= endRow < 8 and 0 <= endCol < 8: #checking if piece goes off the board
					endPiece = self.board[endRow][endCol]
					if endPiece == '--': #empty tile (good)
						moves.append(Move((r, c), (endRow, endCol), self.board))
					elif endPiece[0] == enemyColor: #enemy piece (also good)
						moves.append(Move((r, c), (endRow, endCol), self.board))
						break
					else: #friendly piece (not good)
						break
				else: #off board
					break
		
	def getQueenMoves(self, r, c, moves):
		self.getRookMoves(r, c, moves)
		self.getBishopMoves(r, c, moves)
		
	def getKingMoves(self, r, c, moves): #TODO: add checks and castling
		kingMoves = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
		for i in range(8):
			endRow = r + kingMoves[i][0]
			endCol = c + kingMoves[i][1]
			if 0 <= endRow < 8 and 0 <= endCol < 8:
				endPiece = self.board[endRow][endCol]
				if endPiece == '--': #King cannot capture anyone cuz he would be also exploded which will result in a loss
					moves.append(Move((r, c), (endRow, endCol), self.board))				

class Move():

	ranksToRows = {"1": 7, "2": 6, "3": 5, "4": 4,
				   "5": 3, "6": 2, "7": 1, "8": 0,}
	rowsToRanks = {v: k for k, v in ranksToRows.items()}
	filesToCols = {"a": 0, "b": 1, "c": 2, "d": 3,
				   "e": 4, "f": 5, "g": 6, "h": 7,}
	colsToFiles = {v: k for k, v in filesToCols.items()}

	def __init__ (self, startSq, endSq, board):
		self.piecesCaptured = [["--", "--", "--"], ["--", "--", "--"], ["--", "--", "--"],]
		self.startRow = startSq[0]
		self.startCol = startSq[1]
		self.endRow = endSq[0]
		self.endCol = endSq[1]
		GameState.boomCheck(GameState, self.endRow, self.endCol)
		for r in range(GameState.rowStart, GameState.rowEnd+1, 1):
			for c in range(GameState.colStart, GameState.colEnd+1, 1):
				self.piecesCaptured[r-GameState.rowStart][c-GameState.colStart] = board[r][c] #neighbor check
		self.pieceMoved = board[self.startRow][self.startCol]
		self.moveID = self.startRow * 1000 + self.startCol * 100 + self.endRow * 10 + self.endCol
		print(self.moveID)

	def __eq__(self, other):
		if isinstance(other, Move):
			return self.moveID == other.moveID
		return False

	def getChessNotation(self):
		return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol) #more human-readable noation (e.g. e2e4)

	def getRankFile(self, r, c):
		return self.colsToFiles[c] + self.rowsToRanks[r]