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

	def makeMove(self, move):
		self.board[move.startRow][move.startCol] = "--"
		self.board[move.endRow][move.endCol] = move.pieceMoved
		self.moveLog.append(move)
		self.whiteToMove = not self.whiteToMove #TODO: Add atomic chess rules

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