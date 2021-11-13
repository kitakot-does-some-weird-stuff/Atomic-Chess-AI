import pygame
'''
-------------CONFIGURATION FILE-------------
here you can change visual and game settings
'''
WIDTH = HEIGHT = 480 #screen size in pixels

BOARD_COLORS = [(240, 240, 210), (120, 150, 85)] #board colors in rgb values (pygame.Color("color name") also works)

HIGHLIGHT_SQ_COLOR = (0, 0, 200) #color of selectrd square in rgb values 
HIGHLIGHT_MOVES_COLOR = (255, 200, 0) #color of possible moves in rgb values
HIGHLIGHT_ALPHA = 128 #transparancy of highlighted squares from 0(not transparant) to 255(invisible)


BOARD = [ #initial position
		["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"], #p = Pawn
		["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"], #R = Rook
		["--", "--", "--", "--", "--", "--", "--", "--"], #N = Knight
		["--", "--", "--", "--", "--", "--", "--", "--"], #B = Bishop
		["--", "--", "--", "--", "--", "--", "--", "--"], #Q = Queen
		["--", "--", "--", "--", "--", "--", "--", "--"], #K = King
		["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"], #w = White
		["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]] #b = Black