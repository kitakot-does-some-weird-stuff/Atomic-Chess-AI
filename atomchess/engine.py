from random import gammavariate
import pygame
import copy

class GameState():
	def __init__(self):
		self.board = [ #initial position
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
		self.whiteKingLocation = (7, 4)
		self.blackKingLocation = (0, 4)
		self.inCheck = False
		self.pins = []
		self.checks = []
		self.checkmate = False
		self.stalemate = False
		self.enpassantPossible = () #coords for the square where en passant is possible\
		self.enpassantPossibleLog = [self.enpassantPossible]
		self.currentCastlingRight = CastleRights(True, True, True, True)
		self.castleRightsLog = [CastleRights(self.currentCastlingRight.wks, self.currentCastlingRight.bks,
                                             self.currentCastlingRight.wqs, self.currentCastlingRight.bqs)]
		self.updateCastleRights("")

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
		if self.board[move.endRow][move.endCol] != "--": #if you take any piece, everything but pawns nearby explodes
			self.boom(move.endRow, move.endCol)
			self.board[move.endRow][move.endCol] = "--"
		else:
			self.board[move.endRow][move.endCol] = move.pieceMoved #if not, just move the piece
		self.board[move.startRow][move.startCol] = "--"
		self.moveLog.append(move)
		self.whiteToMove = not self.whiteToMove
		if move.pieceMoved == 'wK':
			self.whiteKingLocation = (move.endRow, move.endCol)
		elif move.pieceMoved == 'bK':
			self.blackKingLocation = (move.endRow, move.endCol)

		if move.isPawnPromotion and move.startCol == move.endCol: #pawn promotion to a queen
			self.board[move.endRow][move.endCol] = move.pieceMoved[0] + 'Q'

		if move.isEnpassantMove: #en passant
			self.board[move.endRow][move.endCol] = "--"
			self.board[move.startRow][move.endCol] = '--'
			self.boom(move.endRow, move.endCol)

		if move.pieceMoved[1] == 'p' and abs(move.startRow - move.endRow) == 2: #en passant only on 2 sq pawn advance
			self.enpassantPossible = ((move.startRow + move.endRow)//2, move.startCol)
		else:
			self.enpassantPossible = ()


		if move.isCastleMove:
			if move.endCol - move.startCol == 2: #kingside
				self.board[move.endRow][move.endCol-1] = self.board[move.endRow][move.endCol+1] #moving the rook
				self.board[move.endRow][move.endCol+1] = '--'
			else: #queenside	
				self.board[move.endRow][move.endCol+1] = self.board[move.endRow][move.endCol-2] #moving the rook
				self.board[move.endRow][move.endCol-2] = '--'

		self.enpassantPossibleLog.append(self.enpassantPossible)

		self.updateCastleRights(move)
		self.castleRightsLog.append(CastleRights(self.currentCastlingRight.wks, self.currentCastlingRight.bks,
							     			     self.currentCastlingRight.wqs, self.currentCastlingRight.bqs))

	def undoMove(self):
		if len(self.moveLog) != 0:
			move = self.moveLog.pop()
			self.board[move.startRow][move.startCol] = move.pieceMoved #move the moved piece back
			for r in range(move.endRow-1, move.endRow+2, 1):
				for c in range(move.endCol-1,move.endCol+2, 1):
					if 0<=r<=7 and 0<=c<=7:
						self.board[r][c] = move.piecesCaptured[r-move.endRow+1][c-move.endCol+1]
			self.whiteToMove = not self.whiteToMove
			if move.pieceMoved == 'wK':
				self.whiteKingLocation = (move.startRow, move.startCol)
			elif move.pieceMoved == 'bK':
				self.blackKingLocation = (move.startRow, move.startCol)

			if move.isEnpassantMove:
				self.board[move.endRow][move.endCol] = '--'

			self.enpassantPossibleLog.pop()
			self.enpassantPossible = self.enpassantPossibleLog[-1]

			self.castleRightsLog.pop() #undoing castling rights
			self.currentCastlingRight = copy.deepcopy(self.castleRightsLog[-1])	

			if move.isCastleMove:
				if move.endCol - move.startCol == 2: #kingside
					self.board[move.endRow][move.endCol+1] = 'wR' if self.whiteToMove else 'bR'
					self.board[move.endRow][move.endCol-1] = '--'
				else: #queenside
					self.board[move.endRow][move.endCol-2] = 'wR' if self.whiteToMove else 'bR'
					self.board[move.endRow][move.endCol+1] = '--'

			self.checkmate = False
			self.stalemate = False	

	def updateCastleRights(self, move):
		if move != "":
			if move.pieceMoved == 'wK':
				self.currentCastlingRight.wks = False
				self.currentCastlingRight.wqs = False
			elif move.pieceMoved == 'bK':
				self.currentCastlingRight.bks = False
				self.currentCastlingRight.bqs = False
		if self.board[7][7] != 'wR':
			self.currentCastlingRight.wks = False
		if self.board[7][0] != 'wR':
			self.currentCastlingRight.wqs = False
		if self.board[0][7] != 'bR':
			self.currentCastlingRight.bks = False
		if self.board[0][0] != 'bR':
			self.currentCastlingRight.bqs = False			

	def getValidMoves(self):
		allyColor = 'w' if self.whiteToMove else 'b'
		tempEnpassantPossible = self.enpassantPossible
		moves = []
		self.inCheck, self.pins, self.checks = self.checkForPinsAndChecks()
		if self.whiteToMove:
			kingRow = self.whiteKingLocation[0]
			kingCol = self.whiteKingLocation[1]
		else:
			kingRow = self.blackKingLocation[0]
			kingCol = self.blackKingLocation[1]
		if self.inCheck:
			if len(self.checks) == 1: #only 1 check
				moves = self.getAllPossibleMoves()
				check = self.checks[0]
				checkRow = check[0]
				checkCol = check[1]
				pieceChecking = self.board[checkRow][checkCol]
				validSquares = []
				if pieceChecking[1] == 'N':
					validSquares = [(checkRow, checkCol)]
				else:
					for i in range(1, 7):
						print(check)
						validSquare = (kingRow + check[2] * i, kingCol + check[3] * i) #check[2] and check[3] are check directions
						validSquares.append(validSquare)
						if validSquare[0] == checkRow and validSquare[1] == checkCol:
							if self.KingNear(validSquare[0], validSquare[1], allyColor):
								validSquares.pop()
							break
						print(validSquares)
				for i in range(len(moves)-1, -1, -1):
					if moves[i].pieceMoved[1] != 'K':
						if not (moves[i].endRow, moves[i].endCol) in validSquares and not self.kingVulnerable(moves[i].endRow, moves[i].endCol) and not ((self.board[moves[i].endRow][moves[i].endCol] == '--' or moves[i].isEnpassantMove) and self.KingNear(moves[i].endRow, moves[i].endCol, allyColor)): #move doesnt block check or capture piece 
							moves.remove(moves[i])
			else: #double check
				moves = self.getAllPossibleMoves()
				for i in range(len(moves)-1, -1, -1):
					if moves[i].pieceMoved[1] != 'K' and not self.kingVulnerable(moves[i].endRow, moves[i].endCol) or ((self.board[moves[i].endRow][moves[i].endCol] != '--' or moves[i].isEnpassantMove) and  self.KingNear(moves[i].endRow, moves[i].endCol, allyColor)): 
							moves.remove(moves[i])
		else: #not in check
			moves = self.getAllPossibleMoves()
			for i in range(len(moves)-1, -1, -1):
					if (self.board[moves[i].endRow][moves[i].endCol] != '--' or moves[i].isEnpassantMove) and self.KingNear(moves[i].endRow, moves[i].endCol, allyColor): #you cant explode your own king
							moves.remove(moves[i])

		self.enpassantPossible = tempEnpassantPossible

		if not self.kingsExist(): #game over by king explosion
			moves = []
			self.checkmate = True
			
		if len(moves) == 0: #game over by checkmate or stalemate
			if self.inCheck:
				self.checkmate = True
			else:
				self.stalemate = True

				
		return moves

	def kingVulnerable(self, r, c):
		if self.board[r][c] == '--':
			return False
		allyColor = 'w' if self.whiteToMove else 'b'
		self.boomCheck(r, c)
		for r1 in range(self.rowStart, self.rowEnd+1, 1):
			for c1 in range(self.colStart, self.colEnd+1, 1):
				if (self.board[r1][c1][0] == allyColor and self.board[r1][c1][1] == 'K'): #frienly king (not good)
					return False
				elif (self.board[r1][c1][0] != allyColor and self.board[r1][c1][1] == 'K'): #enemy king (good)
					return True
		return False

	def kingsExist(self):
		numOfKings = 0
		for r in range(len(self.board)):
			for c in range(len(self.board[r])):
				if self.board[r][c] == 'wK' or self.board[r][c] == 'bK':
					numOfKings += 1
		if numOfKings != 2:
			return False
		return True				

	def checkForPinsAndChecks(self):
		pins = []
		checks = []
		inCheck = False	
		if self.whiteToMove:
			enemyColor = 'b'
			allyColor = 'w'
			startRow = self.whiteKingLocation[0]
			startCol = self.whiteKingLocation[1]
		else:
			enemyColor = 'w'
			allyColor = 'b'
			startRow = self.blackKingLocation[0]
			startCol = self.blackKingLocation[1]
		directions = ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)) #pin traking
		for j in range(len(directions)): #btw if u dont know what pin is, check this: https://www.chess.com/terms/pin-chess
			d = directions[j]
			possiblePin = () #reseting possible pins
			for i in range(1, 8):
				endRow = startRow + d[0] * i
				endCol = startCol + d[1] * i
				if 0 <= endRow < 8 and 0 <= endCol < 8:
					endPiece = self.board[endRow][endCol]
					if endPiece[0] == allyColor and endPiece[1] != 'K':
						if possiblePin == (): #first ally piece can be pinned
							possiblePin = (endRow, endCol, d[0], d[1])
						else: #second ally piece: no pin or check in this direction
							break
					elif endPiece[0] == enemyColor:
						type = endPiece[1]
						if (0 <= j <= 3 and type == 'R') or \
						   (4 <= j <= 7 and type == 'B') or \
						   (i == 1 and type == 'p' and ((enemyColor == 'w' and 6 <= j <= 7) or (enemyColor == 'b' and 4 <= j <= 5))) or \
						   (type == 'Q'):
							if possiblePin == (): #no piece blocking, check
								if not self.KingNear(startRow, startCol, enemyColor):
									inCheck = True
									checks.append((endRow, endCol, d[0], d[1]))
									break
							else: #piece blocking, pin
								pins.append(possiblePin)
								break
						else: #not check
							break
				else: #off board
					break
		knightMoves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
		for m in knightMoves:
			endRow = startRow + m[0]
			endCol = startCol + m[1]
			if 0 <= endRow < 8 and 0 <= endCol < 8:
				endPiece = self.board[endRow][endCol]
				if endPiece[0] == enemyColor and endPiece[1] == 'N' and not self.KingNear(startRow, startCol, enemyColor): #enemy knight attacking the king
					inCheck = True
					checks.append((endRow, endCol, m[0], m[1]))
		return inCheck, pins, checks 

	def KingNear(self, r, c, color):
		for r1 in range(r-1, r+2, 1):
			for c1 in range(c-1, c, 1):
				if 0<=r1<=7 and 0<=c1<=7:
					if (self.board[r1][c1] == "wK" and color == 'w') or (self.board[r1][c1] == "bK" and color == 'b'): 
						return True
		return False

	def squareUnderAttack(self, r, c): #bruh i just copied and modified self.checkForPinsAndChecks()
		underAttack = False	
		if self.whiteToMove:
			enemyColor = 'b'
			allyColor = 'w'
		else:
			enemyColor = 'w'
			allyColor = 'b'
		startRow = r
		startCol = c
		directions = ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)) #pin traking
		for j in range(len(directions)): #btw if u dont know what pin is, check this: https://www.chess.com/terms/pin-chess
			d = directions[j]
			possiblePin = () #reseting possible pins
			for i in range(1, 8):
				endRow = startRow + d[0] * i
				endCol = startCol + d[1] * i
				if 0 <= endRow < 8 and 0 <= endCol < 8:
					endPiece = self.board[endRow][endCol]
					if endPiece[0] == allyColor and endPiece[1] != 'K':
						if possiblePin == (): #first ally piece can be pinned
							possiblePin = (endRow, endCol, d[0], d[1])
						else: #second ally piece: no pin or attack in this direction
							break
					elif endPiece[0] == enemyColor:
						type = endPiece[1]
						if (0 <= j <= 3 and type == 'R') or \
						   (4 <= j <= 7 and type == 'B') or \
						   (i == 1 and type == 'p' and ((enemyColor == 'w' and 6 <= j <= 7) or (enemyColor == 'b' and 4 <= j <= 5))) or \
						   (type == 'Q'):
							if possiblePin == (): #no piece blocking, check
								underAttack = True
								break
							else: #piece blocking, pin
								break
						else: #not attacking
							break
				else: #off board
					break
		knightMoves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
		for m in knightMoves:
			endRow = startRow + m[0]
			endCol = startCol + m[1]
			if 0 <= endRow < 8 and 0 <= endCol < 8:
				endPiece = self.board[endRow][endCol]
				if endPiece[0] == enemyColor and endPiece[1] == 'N': #enemy knight attacking the space
					underAttack = True
		return underAttack

	def getAllPossibleMoves(self):
		moves = []
		for r in range(len(self.board)):
			for c in range(len(self.board[r])):
				turn = self.board[r][c][0]
				if (turn == 'w' and self.whiteToMove) or (turn == 'b' and not self.whiteToMove):
					piece = self.board[r][c][1]
					self.moveFunctions[piece](r, c, moves) #calling all piece type functions(will add the rest l8er)

		return moves		

	def getPawnMoves(self, r, c, moves):
		piecePinned = False
		pinDirection = ()
		for i in range(len(self.pins)-1, -1, -1):
			if self.pins[i][0] == r and self.pins[i][1] == c:
				piecePinned = True
				pinDirection = (self.pins[i][2], self.pins[i][3])
				self.pins.remove(self.pins[i])
				break
		if self.whiteToMove:
			moveAmount = -1
			startRow = 6
			enemyColor = 'b'
			kingRow, kingCol = self.whiteKingLocation
		else:
			moveAmount = 1
			startRow = 1
			enemyColor = 'w'
			kingRow, kingCol = self.blackKingLocation 
			

		if self.board[r+moveAmount][c] == '--': #1 sqare pawn advance
			if not piecePinned or pinDirection == (moveAmount, 0):
				moves.append(Move((r, c), (r+moveAmount, c), self.board))
				if r == startRow and self.board[r+2*moveAmount][c] == '--': #2 square pawn advance
					moves.append(Move((r,c), (r+2*moveAmount, c), self.board))
		if c-1 >= 0:
			if not piecePinned or pinDirection == (moveAmount, -1):
				if self.board[r+moveAmount][c-1][0] == enemyColor: #theres enemy to capture on the left
					moves.append(Move((r, c), (r+moveAmount, c-1), self.board))
				if (r+moveAmount, c-1) == self.enpassantPossible:
					attackingPiece = blockingPiece = False
					if kingRow == r:
						if kingCol < c:
							insideRange = range(kingCol+1, c-1)
							outsideRange = range(c+1, 8)
						else:
							insideRange = range(kingCol-1, c, -1)
							outsideRange = range(c-2, -1, -1)
						for i in insideRange:
							if self.board[r][i] != '--':
								blockingPiece = True
						for i in outsideRange:
							square = self.board[r][i]
							if square[0] == enemyColor and (square[1] == 'R' or square[1] == 'Q'):
								attackingPiece = True
							elif square != '--':
								blockingPiece = True
					if not attackingPiece or blockingPiece:
						moves.append(Move((r, c), (r+moveAmount, c-1), self.board, isEnpassantMove=True))		
		if c+1 <= 7:
			if not piecePinned or pinDirection == (moveAmount, 1):
				if self.board[r+moveAmount][c+1][0] == enemyColor: #same on the right:
					moves.append(Move((r, c), (r+moveAmount, c+1), self.board))
				if (r+moveAmount, c+1) == self.enpassantPossible:
					attackingPiece = blockingPiece = False
					if kingRow == r:
						if kingCol < c:
							insideRange = range(kingCol+1, c)
							outsideRange = range(c+2, 8)
						else:
							insideRange = range(kingCol-1, c+1, -1)
							outsideRange = range(c-1, -1, -1)
						for i in insideRange:
							if self.board[r][i] != '--':
								blockingPiece = True
						for i in outsideRange:
							square = self.board[r][i]
							if square[0] == enemyColor and (square[1] == 'R' or square[1] == 'Q'):
								attackingPiece = True
							elif square != '--':
								blockingPiece = True
					if not attackingPiece or blockingPiece:
						moves.append(Move((r, c), (r+moveAmount, c+1), self.board, isEnpassantMove=True))		

	def getRookMoves(self, r, c, moves):
		piecePinned = False
		pinDirection = ()
		for i in range(len(self.pins)-1, -1, -1):
			if self.pins[i][0] == r and self.pins[i][1] == c:
				piecePinned = True
				pinDirection = (self.pins[i][2], self.pins[i][3])
				if self.board[r][c][1] != 'Q': #cant remove queen from pin on rook moves
					self.pins.remove(self.pins[i])
				break

		directions = ((-1, 0), (0, -1), (1, 0), (0, 1))
		enemyColor = 'b' if self.whiteToMove else 'w'
		for d in directions:
			for i in range(1, 8):
				endRow = r + d[0] * i
				endCol = c + d[1] * i
				if 0 <= endRow < 8 and 0 <= endCol < 8: #checking if piece goes off the board
					if not piecePinned or pinDirection == d or pinDirection == (-d[0], -d[1]):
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
		piecePinned = False
		for i in range(len(self.pins)-1, -1, -1):
			if self.pins[i][0] == r and self.pins[i][1] == c:
				piecePinned = True
				self.pins.remove(self.pins[i])
				break
		knightMoves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
		comradeColor = 'w' if self.whiteToMove else 'b'
		for m in knightMoves:
			endRow = r + m[0]
			endCol = c + m[1]
			if 0 <= endRow < 8 and 0 <= endCol < 8: #checking if piece goes off the board
				if not piecePinned:
					endPiece = self.board[endRow][endCol]
					if endPiece[0] != comradeColor: #not the same color (empty or enemy)
						moves.append(Move((r, c), (endRow, endCol), self.board))
			
	def getBishopMoves(self, r, c, moves):
		piecePinned = False
		pinDirection = ()
		for i in range(len(self.pins)-1, -1, -1):
			if self.pins[i][0] == r and self.pins[i][1] == c:
				piecePinned = True
				pinDirection = (self.pins[i][2], self.pins[i][3])
				self.pins.remove(self.pins[i])
				break
		directions = ((-1, -1), (-1, 1), (1, -1), (1, 1))
		enemyColor = 'b' if self.whiteToMove else 'w'
		for d in directions:
			for i in range(1, 8):
				endRow = r + d[0] * i
				endCol = c + d[1] * i
				if 0 <= endRow < 8 and 0 <= endCol < 8: #checking if piece goes off the board
					if not piecePinned or pinDirection == d or pinDirection == (-d[0], -d[1]):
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
		
	def getKingMoves(self, r, c, moves):
		rowMoves = (-1, -1, -1, 0, 0, 1, 1, 1)
		colMoves = (-1, 0, 1, -1, 1, -1, 0, 1)
		allyColor = 'w' if self.whiteToMove else 'b'
		for i in range(8):
			endRow = r + rowMoves[i]
			endCol = c + colMoves[i]
			if 0 <= endRow < 8 and 0 <= endCol < 8:
				endPiece = self.board[endRow][endCol]
				if endPiece == '--': #King cannot capture anyone cuz he would be also exploded which will result in a loss
					if allyColor == 'w': #place king on a position and check for checks
						self.whiteKingLocation = (endRow, endCol)
					else:
						self.blackKingLocation = (endRow, endCol)
					inCheck, pins, checks = self.checkForPinsAndChecks()
					if not inCheck:
						moves.append(Move((r, c), (endRow, endCol), self.board))
					if allyColor == 'w': #return king to original position
						self.whiteKingLocation = (r, c)
					else:
						self.blackKingLocation = (r, c)
		self.getCastleMoves(r, c, moves)				
		
	def getCastleMoves(self, r, c, moves):
		if self.inCheck:
			return #check, cant castle
		if (self.whiteToMove and self.currentCastlingRight.wks) or (not self.whiteToMove and self.currentCastlingRight.bks):
			self.getKingsideCastleMoves(r, c, moves)	
		if (self.whiteToMove and self.currentCastlingRight.wqs) or (not self.whiteToMove and self.currentCastlingRight.bqs):
			self.getQueensideCastleMoves(r, c, moves)	

	def getKingsideCastleMoves(self, r, c, moves):
		if self.board[r][c+1] == '--' and self.board[r][c+2] == '--':
			if not self.squareUnderAttack(r, c+1) and not self.squareUnderAttack(r, c+2):
				moves.append(Move((r, c), (r, c+2), self.board, isCastleMove=True))

	def getQueensideCastleMoves(self, r, c, moves):
		if self.board[r][c-1] == '--' and self.board[r][c-2] == '--' and self.board[r][c-3] == '--':
			if not self.squareUnderAttack(r, c-1) and not self.squareUnderAttack(r, c-2):
				moves.append(Move((r, c), (r, c-2), self.board, isCastleMove=True))

class CastleRights():
	def __init__(self, wks, bks, wqs, bqs):
		self.wks = wks
		self.bks = bks
		self.wqs = wqs
		self.bqs = bqs

class Move():

	ranksToRows = {"1": 7, "2": 6, "3": 5, "4": 4,
				   "5": 3, "6": 2, "7": 1, "8": 0,}
	rowsToRanks = {v: k for k, v in ranksToRows.items()}
	filesToCols = {"a": 0, "b": 1, "c": 2, "d": 3,
				   "e": 4, "f": 5, "g": 6, "h": 7,}
	colsToFiles = {v: k for k, v in filesToCols.items()}

	def __init__ (self, startSq, endSq, board, isEnpassantMove=False, isCastleMove=False):
		self.piecesCaptured = [["--", "--", "--"], ["--", "--", "--"], ["--", "--", "--"],]
		self.startRow = startSq[0]
		self.startCol = startSq[1]
		self.endRow = endSq[0]
		self.endCol = endSq[1]
		for r in range(self.endRow-1, self.endRow+2, 1):
			for c in range(self.endCol-1, self.endCol+2, 1):
				if 0<=r<=7 and 0<=c<=7:
					self.piecesCaptured[r-self.endRow+1][c-self.endCol+1] = board[r][c] #neighbor check
				else:
					self.piecesCaptured[r-self.endRow+1][c-self.endCol+1] = '--'
		self.pieceMoved = board[self.startRow][self.startCol]
		self.isPawnPromotion = (self.pieceMoved == 'wp' and self.endRow == 0) or (self.pieceMoved == 'bp' and self.endRow == 7) #promotion
		self.isEnpassantMove = isEnpassantMove #en passant
		self.isCastleMove = isCastleMove

		self.isCapture = self.piecesCaptured[1][1] != '--'
		self.moveID = self.startRow * 1000 + self.startCol * 100 + self.endRow * 10 + self.endCol

	def __eq__(self, other):
		if isinstance(other, Move):
			return self.moveID == other.moveID
		return False

	def getChessNotation(self):
		return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol) #more human-readable noation (e.g. e2e4)

	def getRankFile(self, r, c):
		return self.colsToFiles[c] + self.rowsToRanks[r]
	
	def __str__(self):
		if self.isCastleMove:
			return 'O-O' if self.endCol == 6 else 'O-O-O'

		endSquare = self.getRankFile(self.endRow, self.endCol)

		if self.pieceMoved[1] == 'p':
			if self.isCapture:
				return self.colsToFiles[self.startCol] + 'x' + endSquare
			else:
				return endSquare

		moveString = self.pieceMoved[1]
		if self.isCapture:
			moveString += 'x'
		return moveString + endSquare		

