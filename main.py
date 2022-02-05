#!/usr/bin/python3
from chess.variant import AtomicBoard, Move
import chess.pgn
from atomchess.config import *
from atomchess import ai
import pygame as p
import time
import webbrowser

ROWS, COLS = 8, 8
SQUARE_SIZE = boardWidth//COLS
MOVE_LOG_PANEL_HEIGHT = boardHeight

FPS = 60
WIN = pygame.display.set_mode((boardWidth, boardHeight))
IMAGES = {}
pygame.display.set_caption("ACAI")

fenToImg = {'P': 'wp', 'R': 'wR', 'N': 'wN', 'B': 'wB', 'Q': 'wQ', 'K': 'wK',
			'p': 'bp', 'r': 'bR', 'n': 'bN', 'b': 'bB', 'q': 'bQ', 'k': 'bK'}
colToSpace = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 
			  'e': 4, 'f': 5, 'g': 6, 'h': 7,}

p.init()

def loadImages():
	pieces = ["wp", "wR", "wN", "wB", "wQ", "wK", "bp", "bR", "bN", "bB", "bQ", "bK"]
	for piece in pieces:
		IMAGES[piece] = pygame.transform.scale(pygame.image.load(f"atomchess/images/{piece}.png"), (SQUARE_SIZE, SQUARE_SIZE))

def main():
	global board
	fen = initialPosition
	moves = 0
	totalTime = 0
	board = AtomicBoard(fen) if fen != None else AtomicBoard()
	gamePGN = chess.pgn.Game()
	gamePGN = initiatePGN(gamePGN)
	node = gamePGN
	clock = p.time.Clock()
	validMoves = list(board.legal_moves)
	moveMade = False
	animate = False
	loadImages()
	run = True
	sqSelected = () #no square
	playerClicks = []
	playerOne = playerOneHuman
	playerTwo = playerTwoHuman

	while run:
		humanTurn = (board.turn and playerOne) or (not board.turn and playerTwo)
		p.display.update()
		clock.tick(FPS)
		for e in p.event.get():
			if e.type == p.QUIT:
				run = False
			elif e.type == p.MOUSEBUTTONDOWN:
				if humanTurn and not board.is_game_over():
					location = p.mouse.get_pos()
					col = location[0]//SQUARE_SIZE
					row = location[1]//SQUARE_SIZE
					if (sqSelected == (row, col)) or col >= 8 or (len(playerClicks) == 0 and board.piece_at(col+(56-row*8)) == None):
						sqSelected = () #deselect
						playerClicks = []
					else:
						sqSelected = (row, col) #click #1
						playerClicks.append(col+(56-row*8))
					if len(playerClicks) == 2:
						try:
							move = chess.Move(playerClicks[0], playerClicks[1], 5 if board.piece_type_at(playerClicks[0]) == 1 and (0 <= playerClicks[1] <= 7 or 56 <= playerClicks[1] <= 63) else None ) 
							board.push_san(board.san(move))
							node = node.add_variation(move)
							playerClicks = []
							moveMade = True
							animate = True
							sqSelected = ()
						except ValueError:
							pass
						except AssertionError:
							pass						
						if not moveMade:
							playerClicks = []

			elif e.type == p.KEYDOWN:
				if e.key == p.K_z:
					board.pop()
				if e.key == p.K_r:
					board = chess.variant.AtomicBoard(fen) if fen != None else chess.variant.AtomicBoard()
					moves = 0
					totalTime = 0
					sqSelected = ()
					playerClicks = []
					validMoves = list(board.legal_moves)
					moveMade = False
					animate = False
					gamePGN = chess.pgn.Game()
					gamePGN = initiatePGN(gamePGN)
					node = gamePGN
				if e.key == pygame.K_e: #export to lichess.org
					gameLink = 'https://lichess.org/paste?pgn=[Variant+""Atomic"""]'
					gameLink += str(gamePGN).replace('\n', '+').replace(' ', '+') 
					webbrowser.open(gameLink)	

		if not board.is_game_over() and not humanTurn and len(validMoves) != 0:
			t1 = time.time()
			aiMove = ai.findBestMove(board, validMoves)
			if aiMove == None:
				aiMove = ai.findRandomMove(board, validMoves)
			print(aiMove)
			board.push(aiMove)
			node = node.add_variation(aiMove)
			moveMade = True
			animate = True
			t2 = time.time()
			t = round((t2-t1)*100000)
			totalTime += t
			moves += 1
			print(f"move time: {t/100} ms")

		if moveMade:
			if animate:
				pass
				#animateMove(gs.moveLog[-1], WIN, gs.board, clock)
			validMoves = list(board.legal_moves)
			moveMade = False
			pygame.display.set_caption(f"ACAI")
			if board.is_game_over() and not (playerOneHuman and playerTwoHuman):
				print(f'avg move time: {round(totalTime/moves)/100} ms')

		if board.is_game_over():
			if board.is_variant_end or board.is_checkmate:
				if board.turn:
					text = 'Чёрные побеждают!'
					gamePGN.headers['Result'] = '""0-1""'
				else:
					text = 'Белые побеждают!'
					gamePGN.headers['Result'] = '""1-0""'
			else:
				text = 'Ничья!'
				gamePGN.headers['Result'] = '""1/2-1/2""'
			#drawEndGameText(WIN, text)
		drawGameState(WIN, sqSelected, validMoves)		
	p.quit	

def drawGameState(screen, sqSelected, validMoves):
	drawBoard(screen)
	highlightSquares(screen, sqSelected, validMoves)
	drawPieces(screen)

def highlightSquares(screen, sqSelected, validMoves):
	s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE))
	s.set_alpha(highlightAlpha)
	if sqSelected != ():
		r, c = sqSelected
		if board.color_at(c+(56-r*8)) == board.turn:
			s.fill(highlightSqColor)
			screen.blit(s, (c*SQUARE_SIZE, r*SQUARE_SIZE)) #Highlighting selected piece
			s.fill(highlightMovesColor)
			for m in validMoves:
				if 8-int(str(m)[1]) == r and colToSpace[str(m)[0]] == c:
					screen.blit(s, (colToSpace[str(m)[2]]*SQUARE_SIZE, (8-int(str(m)[3]))*SQUARE_SIZE))
	s.fill(highlightLastMoveColor)
	try:
		screen.blit(s, (colToSpace[str(board.peek())[0]]*SQUARE_SIZE, (8-int(str(board.peek())[1]))*SQUARE_SIZE))
		screen.blit(s, (colToSpace[str(board.peek())[2]]*SQUARE_SIZE, (8-int(str(board.peek())[3]))*SQUARE_SIZE))
	except IndexError:
		pass


def drawBoard(screen):
	global colors
	colors = boardColors
	for r in range(ROWS):
		for c in range(COLS):
			color = colors[((r+c) % 2)]		
			pygame.draw.rect(screen, color, (c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def drawPieces(screen):
	for i in range(64):
		if board.piece_at(i) != None:
			piece = fenToImg[board.piece_at(i).symbol()]
			screen.blit(IMAGES[piece], pygame.Rect(i%8*SQUARE_SIZE, boardHeight-((i//8+1)*SQUARE_SIZE), SQUARE_SIZE, SQUARE_SIZE))			

def initiatePGN(pgn):
	pgn.headers['Event'] = '""Python chess Ai game by Kitakot""'
	pgn.headers['Site'] = '"""-""'
	pgn.headers['Date'] = '""-""'
	pgn.headers['Round'] = '""-""'
	pgn.headers['Result'] = '""*""'
	pgn.headers['White'] = '""Human""' if playerOneHuman else '""AI""'
	pgn.headers['Black'] = '""Human""' if playerTwoHuman else '""AI""'
	return pgn


if __name__ == '__main__':
	main()