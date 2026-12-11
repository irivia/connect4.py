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