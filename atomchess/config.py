import pygame
'''
-------------CONFIGURATION FILE-------------
here you can change visual and game settings
'''
boardWidth = boardHeight = 480 #screen size in pixels
moveLogPanelWidth = 320

boardColors = [(240, 240, 210), (120, 150, 85)] #board colors in rgb values (pygame.Color("color name") also works)

highlightSqColor = (0, 0, 200) #color of selectrd square in rgb values 
highlightMovesColor = (255, 200, 0) #color of possible moves in rgb values
highlightAlpha = 128 #transparancy of highlighted squares from 0(not transparant) to 255(invisible)

animationSpeed = 3 #animation speed (lower is faster)

playerOneHuman = False #True -> human is playing
playerTwoHuman = False #False -> ai is playing

aiDepth = 4 #how many moves ahead does ai look

#unfortunatly initial board position is hard coded, you can change it in engine.py