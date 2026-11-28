class ParallaksKiht:
    def __init__(self, pilt, tegur_x, tegur_y=0.0, alus_y=0):
        self.pilt = pilt
        self.tegur_x = tegur_x
        self.tegur_y = tegur_y
        self.alus_y = alus_y
        self.laius = self.pilt.get_width()
    
    def render(self, pind, nihe):
        x = -(int(nihe[0] * self.tegur_x) % self.laius)
        y = self.alus_y - int(nihe[1] * self.tegur_y)
        while x < pind.get_width():
            pind.blit(self.pilt, (x,y))
            x += self.laius