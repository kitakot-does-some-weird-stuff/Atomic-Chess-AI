#!/usr/bin/python3
import pygame
import webbrowser
from atomchess.config import *
from atomchess import engine, ai
import time

ROWS, COLS = 8, 8
SQUARE_SIZE = boardWidth//COLS
MOVE_LOG_PANEL_WIDTH = moveLogPanelWidth
MOVE_LOG_PANEL_HEIGHT = boardHeight

FPS = 60
WIN = pygame.display.set_mode((boardWidth+MOVE_LOG_PANEL_WIDTH, boardHeight))
IMAGES = {}
pygame.display.set_caption("ACAI (dumb but optimized (or is it))")

pygame.init()

def loadImages():
	pieces = ["wp", "wR", "wN", "wB", "wQ", "wK", "bp", "bR", "bN", "bB", "bQ", "bK"]
	for piece in pieces:
		IMAGES[piece] = pygame.transform.scale(pygame.image.load(f"atomchess/images/{piece}.png"), (SQUARE_SIZE, SQUARE_SIZE))

def main():
	fiftyMoves = 0
	totalTime = 0
	moves = 0
	clock = pygame.time.Clock()
	moveLogFont = pygame.font.SysFont("Arial", 14, False, False)
	gs = engine.GameState()
	validMoves = gs.getValidMoves()
	moveMade = False
	animate = False
	loadImages()
	run = True
	sqSelected = () #no square
	playerClicks = []
	gameOver = False
	playerOne = playerOneHuman
	playerTwo = playerTwoHuman
	while run:
		humanTurn = (gs.whiteToMove and playerOne) or (not gs.whiteToMove and playerTwo)
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				run = False

			elif event.type == pygame.MOUSEBUTTONDOWN:
				if not gameOver and humanTurn:
					location = pygame.mouse.get_pos() #xy
					col = location[0]//SQUARE_SIZE
					row = location[1]//SQUARE_SIZE
					if (sqSelected == (row, col)) or col >= 8:
						sqSelected = () #deselect
						playerClicks = []
					else:
						sqSelected = (row, col) #click #1
						playerClicks.append(sqSelected)
					if len(playerClicks) == 2:
						move = engine.Move(playerClicks[0], playerClicks[1], gs.board) #click #2
						for i in range(len(validMoves)):
							if move == validMoves[i]:
								gs.makeMove(validMoves[i])
								playerClicks = []
								moveMade = True
								animate = True
								sqSelected = ()							
						if not moveMade:
							playerClicks = [sqSelected]

			elif event.type == pygame.KEYDOWN: #undo move by pressing z
				if event.key == pygame.K_z:
					gs.undoMove()
					gameOver = False
					gs.checkmate = False
					gs.stalemate = False
					validMoves = gs.getValidMoves()
					moveMade = True
					animate = False
				if event.key == pygame.K_r: #reset by pressing r
					print("=====NEW GAME=====")
					fiftyMoves = 0
					totalTime = 0
					moves = 0
					gs = engine.GameState()
					validMoves = gs.getValidMoves()
					sqSelected = ()
					playerClicks = []
					gameOver = False
					moveMade = False
					animate = False
					humanTurn = (gs.whiteToMove and playerOne) or (not gs.whiteToMove and playerTwo)
				if event.key == pygame.K_e: #export to lichess.org
					gameLink = 'https://lichess.org/paste?pgn=[Variant+""Atomic"""]+'
					for i in range(len(moveTexts)):
						gameLink += moveTexts[i].replace(' ', '+')
					webbrowser.open(gameLink)
					

		if not gameOver and not humanTurn:
			t1 = time.time()
			aiMove = ai.findBestMove(gs, validMoves)
			if aiMove == None:
				aiMove = ai.findRandomMove(validMoves)
			gs.makeMove(aiMove)
			moveMade = True
			animate = True
			t2 = time.time()
			t = round((t2-t1)*1000)
			totalTime += t
			moves += 1
			print(f"move time: {t} ms")						

		if moveMade:
			if animate:
				animateMove(gs.moveLog[-1], WIN, gs.board, clock)
			validMoves = gs.getValidMoves()
			moveMade = False
			pygame.display.set_caption(f"ACAI (Dumb but optimized(or is it?)) (Score: {ai.scoreBoard(gs)})")
			if len(gs.moveLog) > 0:
				fiftyMoves = fiftyMoveCheck(gs.moveLog[-1], gs, fiftyMoves)
			if (gs.checkmate or gs.stalemate) and moves != 0:
				print(f'avg move time: {round(totalTime/moves)} ms')

		drawGameState(WIN, gs, validMoves, sqSelected, moveLogFont)
		if gs.checkmate or gs.stalemate:
			gameOver = True
			if gs.checkmate:
				if gs.whiteToMove:
					text = 'Чёрные побеждают!'
				else:
					text = 'Белые побеждают!'
			elif gs.stalemate:
				text = 'Ничья!'
			drawEndGameText(WIN, text)
		pygame.display.update()
		clock.tick(FPS)
	pygame.quit()

def drawGameState(screen, gs, validMoves, sqSelected, moveLogFont):
	drawBoard(screen)
	highlightSquares(screen, gs, validMoves, sqSelected)	
	drawPieces(screen, gs.board)
	drawMoveLog(screen, gs, moveLogFont)

def drawBoard(screen):
	global colors
	colors = boardColors
	for r in range(ROWS):
		for c in range(COLS):
			color = colors[((r+c) % 2)]		
			pygame.draw.rect(screen, color, (c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def drawPieces(screen, board):
	for r in range(ROWS):
		for c in range(COLS):
			piece = board[r][c]
			if piece != "--":
				screen.blit(IMAGES[piece], pygame.Rect(c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))	

def drawMoveLog(screen, gs, font):
	global moveTexts
	moveLogRect = pygame.Rect(boardWidth, 0, MOVE_LOG_PANEL_WIDTH, MOVE_LOG_PANEL_HEIGHT)
	pygame.draw.rect(screen, (0, 0, 0), moveLogRect)
	moveLog = gs.moveLog
	moveTexts = []
	for i in range(0, len(moveLog), 2):
		moveString = str(i//2 + 1) + '. ' + str(moveLog[i]) + ' '
		if i+1 < len(moveLog):
			moveString += str(moveLog[i+1]) + ' '
		moveTexts.append(moveString)	

	movesPerRow = 4
	padding = 5
	lineSpacing = 2
	textY = padding
	for i in range(0, len(moveTexts), movesPerRow):
		text = ''
		for j in range(movesPerRow):
			if i+j < len(moveTexts):
				text += moveTexts[i+j]
		textObject = font.render(text, True, pygame.Color('White'))
		textLocation = moveLogRect.move(padding, textY)
		screen.blit(textObject, textLocation)
		textY += textObject.get_height() + lineSpacing							

def highlightSquares(screen, gs, validMoves, sqSelected):
	if sqSelected != ():
		r, c = sqSelected
		if gs.board[r][c][0] == ('w' if gs.whiteToMove else 'b'):
			s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE))
			s.set_alpha(highlightAlpha)
			s.fill(highlightSqColor)
			screen.blit(s, (c*SQUARE_SIZE, r*SQUARE_SIZE)) #Highlighting selected piece

			s.fill(highlightMovesColor)
			for move in validMoves:
				if move.startRow == r and move.startCol == c:
					screen.blit(s, (move.endCol*SQUARE_SIZE, move.endRow*SQUARE_SIZE))

def animateMove(move, screen, board, clock):
	global colors
	dR = move.endRow - move.startRow
	dC = move.endCol - move.startCol
	framesPerSquare = animationSpeed
	if framesPerSquare == 0:
		framesPerSquare = -1
	frameCount = (abs(dR) + abs(dC)) * framesPerSquare
	for frame in range(frameCount + 1):
		r, c = (move.startRow + dR*frame/frameCount, move.startCol + dC*frame/frameCount)
		drawBoard(screen)
		drawPieces(screen, board)
		color = colors[(move.endRow + move.endCol) % 2]
		endSquare = pygame.Rect(move.endCol*SQUARE_SIZE, move.endRow*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
		pygame.draw.rect(screen, color, endSquare)
		screen.blit(IMAGES[move.pieceMoved], pygame.Rect(c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
		pygame.display.update()
		clock.tick(FPS)

def fiftyMoveCheck(move, gs, fiftyMoves):
	if move.pieceMoved[1] != 'p' and move.piecesCaptured[1][1] == '--':
		fiftyMoves += 1
	else:
		fiftyMoves = 0
	if fiftyMoves == 100:
		gs.stalemate = True
		print('Draw by fifty move rule')
	return fiftyMoves			

def drawEndGameText(screen, text):
	text2 = 'R - Начать заново'
	text3 = 'E - Экспортировать партию'
	font = pygame.font.SysFont("comicsansms", 32, True, False)
	textObject = font.render(text, 0, (190, 190, 190))
	textLocation = pygame.Rect(0, 0, boardWidth, boardHeight).move(boardWidth/2 - textObject.get_width()/2, boardHeight/2 - textObject.get_height()/2)
	screen.blit(textObject, textLocation)
	textObject = font.render(text, 0, (0, 0, 0))
	screen.blit(textObject, textLocation.move(2, 2))

	textObject = font.render(text2, 0, (190, 190, 190))
	textLocation = pygame.Rect(0, 30, boardWidth, boardHeight).move(boardWidth/2 - textObject.get_width()/2, boardHeight/2 - textObject.get_height()/2)
	screen.blit(textObject, textLocation)
	textObject = font.render(text2, 0, (0, 0, 0))
	screen.blit(textObject, textLocation.move(2, 2))

	textObject = font.render(text3, 0, (190, 190, 190))
	textLocation = pygame.Rect(0, 60, boardWidth, boardHeight).move(boardWidth/2 - textObject.get_width()/2, boardHeight/2 - textObject.get_height()/2)
	screen.blit(textObject, textLocation)
	textObject = font.render(text3, 0, (0, 0, 0))
	screen.blit(textObject, textLocation.move(2, 2))		

			
if __name__ == "__main__":
	main()