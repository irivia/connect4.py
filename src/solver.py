from connect4 import Connect4

class Transposition:
    def __init__(self, score, depth):
        self.__score = score
        self.__depth = depth
    def score(self):
        return self.__score
    def depth(self):
        return self.__depth

transposition_table = {}

def negamax(position, depth, alpha=-999999999999999, beta=999999999999999):
    if depth == 0:
        return 0

    if position.get_nmoves() == position.width() * position.height():
        return 0

    key = position.get_key()
    cached = transposition_table.get(key)
    if cached != None and cached.depth() >= depth:
        return cached.score()

    for i in range(position.width()):
        if position.can_play(i) and position.is_winning(position.get_play(i)) != position.lost():
            score = (position.width()*position.height() + 1 - position.get_nmoves()) / 2
            transposition_table[key] = Transposition(score, depth)
            return score

    max = (position.width()*position.height() - 1 - position.get_nmoves()) / 2

    if beta > max:
        beta = max
        if alpha >= beta:
            transposition_table[key] = Transposition(beta, depth)
            return beta

    for i in position.column_order():
        if position.can_play(i):
            position2 = Connect4(position)
            position2.play(i)
            score = -negamax(position2, depth - 1, -beta, -alpha)
            if score >= beta:
                transposition_table[key] = Transposition(score, depth)
                return score
            if score > alpha:
                alpha = score

    transposition_table[key] = Transposition(alpha, depth)
    return alpha


def solve(position, depth, weak=False):
    min = -(position.width()*position.height() -   position.get_nmoves())/2;
    max =  (position.width()*position.height()+1 - position.get_nmoves())/2;
    if weak:
        min = -1
        max = 1
    while min < max:
        med = min + (max - min)/2
        if med <= 0 and min/2 < med:
            med = min/2 
        elif med >= 0 and max/2 > med:
            med = max/2
        r = negamax(position, depth, alpha=med, beta=med+1)
        if r <= med:
            max = r
        else:
            min = r
    return min