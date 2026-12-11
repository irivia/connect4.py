from connect4 import Connect4

transposition_table = {}

def negamax(position, depth, alpha=-999999999999999, beta=999999999999999):
    if depth == 0:
        return 0

    key = position.get_key()
    cached = transposition_table.get(key)
    if cached:
        return cached

    if position.get_nmoves() == position.width() * position.height():
        return 0
    
    for i in range(position.width()):
        if position.can_play(i) and position.is_winning(position.get_play(i)) != position.lost():
            return (position.width()*position.height() + 1 - position.get_nmoves()) / 2
        
    max = (position.width()*position.height() - 1 - position.get_nmoves()) / 2

    if beta > max:
        beta = max
        if alpha >= beta: return beta

    for i in position.column_order():
        if position.can_play(i):
            position2 = Connect4(position)
            position2.play(i)
            score = -negamax(position2, depth - 1, -beta, -alpha)
            if score >= beta:
                return score
            if score > alpha:
                alpha = score
    
    transposition_table[key] = alpha
    return alpha
