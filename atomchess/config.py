'''
-------------CONFIGURATION FILE-------------
here you can change visual and game settings
'''
WIDTH = HEIGHT = 480 #screen size in pixels

COLORS = [(240, 240, 210), (120, 150, 85)] #board colors in rgb values

BOARD = [ #initial position
		["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"], #p = Pawn
		["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"], #R = Rook
		["--", "--", "--", "--", "--", "--", "--", "--"], #N = Knight
		["--", "--", "--", "--", "--", "--", "--", "--"], #B = Bishop
		["--", "--", "--", "--", "--", "--", "--", "--"], #Q = Queen
		["--", "--", "--", "--", "--", "--", "--", "--"], #K = King
		["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"], #w = White
		["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]] #b = Black