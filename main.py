#!/usr/bin/python3 for linux users
import pygame
from atomchess.config import *
from atomchess import engine

ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH//COLS

FPS = 15
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
IMAGES = {}
pygame.display.set_caption("Bruh")

def loadImages():
	pieces = ["wp", "wR", "wN", "wB", "wQ", "wK", "bp", "bR", "bN", "bB", "bQ", "bK"]
	for piece in pieces:
		IMAGES[piece] = pygame.transform.scale(pygame.image.load(f"atomchess/images/{piece}.png"), (SQUARE_SIZE, SQUARE_SIZE))

def main():
	clock = pygame.time.Clock()
	gs = engine.GameState()
	validMoves = gs.getValidMoves()
	moveMade = False

	loadImages()
	run = True
	sqSelected = () #no square
	playerClicks = []
	while run:
		clock.tick(FPS)
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				run = False

			elif event.type == pygame.MOUSEBUTTONDOWN:
				location = pygame.mouse.get_pos() #xy
				col = location[0]//SQUARE_SIZE
				row = location[1]//SQUARE_SIZE
				if (sqSelected == (row, col)) or (gs.board[row][col] == '--' and sqSelected == ()):
					sqSelected = () #deselect
					playerClicks = []
				else:
					sqSelected = (row, col) #click #1
					playerClicks.append(sqSelected)
				if len(playerClicks) == 2:
					move = engine.Move(playerClicks[0], playerClicks[1], gs.board) #click #2
					print(move.getChessNotation())
					for i in range(len(validMoves)):
						if move == validMoves[i]:
							gs.makeMove(validMoves[i])
							moveMade = True
							sqSelected = ()
							playerClicks = []
					if not moveMade:
						playerClicks = [sqSelected]

			elif event.type == pygame.KEYDOWN: #undo move by pressing z
				if event.key == pygame.K_z:
					gs.undoMove()
					validMoves = gs.getValidMoves()
					moveMade = True

		if moveMade:
			validMoves = gs.getValidMoves()
			moveMade = False
		drawGameState(WIN, gs, sqSelected)
		pygame.display.update()

	pygame.quit()

def drawGameState(screen, gs, sqSelected):
	drawBoard(screen, gs.board)
	drawPieces(screen, gs.board, sqSelected, gs)

def drawBoard(screen, board):
	for r in range(ROWS):
		for c in range(COLS):
			color = COLORS[((r+c) % 2)]
			pygame.draw.rect(screen, color, (c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def drawPieces(screen, board, sqSelected, gs):
	for r in range(ROWS):
		for c in range(COLS):
			piece = board[r][c]
			if piece != "--":
				screen.blit(IMAGES[piece], pygame.Rect(c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))				
				if sqSelected == (r, c) and ((board[r][c][0] == 'w' and gs.whiteToMove) or (board[r][c][0] == 'b' and not gs.whiteToMove)):
					highlightSquare(screen, r, c, SQUARE_SIZE)

def highlightSquare(screen, r, c, size):
	s = pygame.Surface((size, size))
	s.set_alpha(128)
	s.fill((255, 255, 255))
	screen.blit(s, (c*size, r*size)) #Highlighting selected piece
			
if __name__ == "__main__":
	main()