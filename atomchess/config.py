
import pygame
'''
-------------CONFIGURATION FILE-------------
here you can change visual and game settings
'''
boardWidth = boardHeight = 480 #screen size in pixels

boardColors = [(240, 240, 210), (120, 150, 85)] #board colors in rgb values (pygame.Color("color name") also works)

highlightSqColor = (0, 0, 200) #color of selectrd square in rgb values 
highlightMovesColor = (255, 200, 0) #color of possible moves in rgb values
highlightLastMoveColor = (200, 170, 30)
highlightAlpha = 128 #transparancy of highlighted squares from 0(not transparant) to 255(invisible)

animationSpeed = 3 #animation speed (lower is faster)

playerOneHuman = False #True -> human is playing
playerTwoHuman = False #False -> ai is playing

aiDepth = 4 #how many moves ahead does ai look

initialPosition = None #initial position in FEN notation. put None for standard game