import random
'''
random move ai
'''

def findRandomMove(validMoves):
	return validMoves[random.randint(0, len(validMoves)-1)]