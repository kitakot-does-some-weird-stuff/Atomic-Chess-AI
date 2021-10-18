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
			if self.board[move.endRow][move.endCol] != "--":
				self.boom(move.endRow, move.endCol)
				self.board[move.endRow][move.endCol] = "--"
			else:
				self.board[move.endRow][move.endCol] = move.pieceMoved
			self.board[move.startRow][move.startCol] = "--"
			self.moveLog.append(move)
			self.whiteToMove = not self.whiteToMove



class Move():

	ranksToRows = {"1": 7, "2": 6, "3": 5, "4": 4,
				   "5": 3, "6": 2, "7": 1, "8": 0,}
	rowsToRanks = {v: k for k, v in ranksToRows.items()}
	filesToCols = {"a": 0, "b": 1, "c": 2, "d": 3,
				   "e": 4, "f": 5, "g": 6, "h": 7,}
	colsToFiles = {v: k for k, v in filesToCols.items()}

	def __init__ (self, startSq, endSq, board):
		self.startRow = startSq[0]
		self.startCol = startSq[1]
		self.endRow = endSq[0]
		self.endCol = endSq[1]
		self.pieceMoved = board[self.startRow][self.startCol]
		self.pieceCaptured = board[self.endRow][self.endCol]

	def getChessNotation(self):
		return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol)

	def getRankFile(self, r, c):
		return self.colsToFiles[c] + self.rowsToRanks[r]