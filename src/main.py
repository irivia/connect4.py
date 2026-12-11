#!/usr/bin/env python3

import pygame
import numpy as np

class Connect4:
    def width(self): 
        return 7
    def height(self):
        return 6
    def bottom(self):
        return 0x7f
    def lost(self):
        return 0
    def horizontal(self):
        return 1 << 0
    def vertical(self):
        return 1 << 1
    def diagonal1(self):
        return 1 << 2
    def diagonal2(self):
        return 1 << 3

    def __init__(self, game=None):
        if game == None:
            self.__mask = 0
            self.__position = 0
            self.__moves = 0
        else:
            self.__mask = game.get_mask()
            self.__position = game.get_pos()
            self.__moves = game.get_nmoves()
        self.__column_order = []
        for i in range(self.width()):
            order = int(self.width() // 2 + (1 - 2 * (i % 2)) * (i + 1) // 2)
            self.__column_order.append(order)

    def get_play(self, col):
        position = self.__position ^ self.__mask
        mask = self.__mask | (np.uint64(self.__mask + self.bottom_mask(col)))
        return position ^ mask
    
    def column_order(self):
        return self.__column_order

    def get_pos(self):
        return self.__position

    def get_mask(self):
        return self.__mask

    def get_nmoves(self):
        return self.__moves

    def get_key(self):
        return self.__position + self.__mask

    def can_play(self, col):
        return (self.__mask & self.top_mask(col)) == 0

    def top_mask(self, col):
        return (np.uint64(1) << (self.height() - 1)) << col*(self.height()+1)

    def play(self, col):
        self.__position ^= self.__mask
        self.__mask |= np.uint64(self.__mask + self.bottom_mask(col))
        self.__moves += 1
        return self.__position ^ self.__mask

    def bottom_mask(self, col):
        return np.uint64(1) << col*(self.height() + 1)
    
    def is_winning(self, pos=-1):
        configuration = self.lost()
        height = self.height()

        # horizontal 
        m = pos & (pos >> (height + 1))
        if m & (m >> (2 * (height+1))):
            configuration |= self.horizontal()

        # diagonal 1
        m = pos & (pos >> height)
        if m & (m >> (2*height)):
            configuration |= self.diagonal1()

        # diagonal 2 
        m = pos & (pos >> (height + 2))
        if m & (m >> (2* (height+2))):
            configuration |= self.diagonal2()

        # vertical;
        m = pos & (pos >> 1)
        if m & (m >> 2):
            configuration |= self.vertical()

        return configuration

# pygame setup
pygame.init()
screen = pygame.display.set_mode((700, 650))
clock = pygame.time.Clock()
running = True
dt = 0

player_pos = pygame.Vector2(screen.get_width() / 2, screen.get_height() / 2)
x_padding = 20
rect_width = screen.get_width() - x_padding*2
square_width = rect_width / 7

y_padding = 20
rect_height = screen.get_height() - y_padding*2
square_height = rect_height / 6

screen_color = "0x181818"
columns = [0 for i in range(7)]
board = [[0 for x in range(7)] for y in range(6)]

RED=1
YEL=2

game = Connect4()
player = RED

can_press = True
game_running = True
won = game.lost()
col = -1
row = -1
played = False
player_pos = 0

def get_board_range_hor(x, y, color):
    x_min = x
    x_max = x
    for i in range(x, -1, -1):
        if board[y][i] == color:
            x_min = i
        else: break
    for i in range(x, 7):
        if board[y][i] == color:
            x_max = i
        else: break
    return range(x_min, x_max+1)

def get_board_range_ver(x, y, color):
    y_min = y
    y_max = y
    for i in range(y, -1, -1):
        if board[i][x] == color:
            y_min = i
        else: break
    for i in range(y, 6):
        if board[i][x] == color:
            y_max = i
        else: break
    return range(y_min, y_max+1)

def get_diagonal1_pieces(x, y, color):
    pieces = []
    r = y
    c = x
    while r < 6 and c >= 0:
        if board[r][c] == color:
            pieces.append([c, r])
        else: break
        r += 1;
        c -= 1;
    r = y - 1
    c = x + 1
    while r >= 0 and c < 7:
        if board[r][c] == color:
            pieces.append([c, r])
        else: break
        r -= 1;
        c += 1;
    return pieces

def get_diagonal2_pieces(x, y, color):
    pieces = []
    r = y
    c = x
    while r < 6 and c < 7:
        if board[r][c] == color:
            pieces.append([c, r])
        else: break
        r += 1;
        c += 1;
    r = y - 1
    c = x - 1
    while r >= 0 and c >= 0:
        if board[r][c] == color:
            pieces.append([c, r])
        else: break
        r -= 1;
        c -= 1;
    return pieces


def negamax(position, depth, alpha=-999999999999999, beta=999999999999999):
    if depth == 0:
        return 0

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
    
    return alpha


while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # fill the screen with a color to wipe away anything from last frame
    screen.fill(screen_color)

    rect = pygame.Rect(x_padding, y_padding, rect_width, rect_height)
    pygame.draw.rect(screen, "blue", rect)

    for i in range(6):
        for j in range(7):
            x = (x_padding + square_width * (j+1)) - square_width/2
            y = screen.get_height() - ((y_padding + square_height * (i+1)) - square_height/2)
            if board[i][j] == RED:
                pygame.draw.circle(screen, "red", pygame.Vector2(x, y), square_width/2.2)
            elif board[i][j] == YEL:
                pygame.draw.circle(screen, "yellow", pygame.Vector2(x, y), square_width/2.2)
            else:
                pygame.draw.circle(screen, screen_color, pygame.Vector2(x, y), square_width/2.2)

    if game_running and player == YEL:
        min = 999999999999999999999999999999
        col = -1
        for i in range(0, 7):
            if game.can_play(i):
                position = Connect4(game)
                position.play(i)
                score = negamax(position, 9)
                if score > min:
                    continue
                min = score
                col = i
        if col != -1:
            ai_pos = game.play(col)
            row = columns[col]
            board[row][col] = player
            columns[col] += 1
            won = game.is_winning(ai_pos)
            played = True

    mouse = pygame.mouse.get_pos()
    if game_running and not played:
        col = -1
        for i in range(7):
            x_min = x_padding + square_width * i
            x_max = x_min + square_width
            if mouse[0] > x_min and mouse[0] < x_max:
                s = pygame.Surface((square_width, rect_height))
                s.set_alpha(100)
                s.fill((255,255,255))
                screen.blit(s, (x_min, y_padding))

                rect = pygame.Rect(x_min, y_padding, square_width, rect_height)
                pygame.draw.rect(s, pygame.Color(200, 200, 200), rect)
                col = i
                break
        pressed_mouse = pygame.mouse.get_pressed(3)
        if can_press and pressed_mouse[0] and col != -1:
            if game.can_play(col):
                player_pos = game.play(col)
                row = columns[col]
                board[row][col] = player
                columns[col] += 1
                played = True
                won = game.is_winning(player_pos)
            can_press = False
        elif not pressed_mouse[0]:
            can_press = True
    
    if won != game.lost():
        game_running = False
        if won & game.vertical():
            for i in get_board_range_ver(col, row, player):
                x = (x_padding + square_width * (col+1)) - square_width/2
                y = screen.get_height() - ((y_padding + square_height * (i+1)) - square_height/2)
                pygame.draw.circle(screen, "green", pygame.Vector2(x, y), square_width/2.2)
        if won & game.horizontal():
            for i in get_board_range_hor(col, row, player):
                x = (x_padding + square_width * (i+1)) - square_width/2
                y = screen.get_height() - ((y_padding + square_height * (row+1)) - square_height/2)
                pygame.draw.circle(screen, "green", pygame.Vector2(x, y), square_width/2.2)
        if won & game.diagonal1():
            for p in get_diagonal1_pieces(col, row, player):
                x = (x_padding + square_width * (p[0]+1)) - square_width/2
                y = screen.get_height() - ((y_padding + square_height * (p[1]+1)) - square_height/2)
                pygame.draw.circle(screen, "green", pygame.Vector2(x, y), square_width/2.2)
        if won & game.diagonal2():
            for p in get_diagonal2_pieces(col, row, player):
                x = (x_padding + square_width * (p[0]+1)) - square_width/2
                y = screen.get_height() - ((y_padding + square_height * (p[1]+1)) - square_height/2)
                pygame.draw.circle(screen, "green", pygame.Vector2(x, y), square_width/2.2)



    if game_running and played:
        player = YEL if player == RED else RED
        played = False

    # flip() the display to put your work on screen
    pygame.display.flip()

    # limits FPS to 60
    # dt is delta time in seconds since last frame, used for framerate-
    # independent physics.
    dt = clock.tick(60) / 1000

pygame.quit()
