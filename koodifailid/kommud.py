import os
import re
import pygame

def lae_pilt(tee, preserve_alpha=False):
    pilt = pygame.image.load(tee)
    if preserve_alpha:
        return pilt.convert_alpha()
    pilt = pilt.convert()
    pilt.set_colorkey((0, 0, 0))
    return pilt

def lae_pildid(tee, preserve_alpha=False):
    pildid = []
    for pildi_nimi in sorted(
        os.listdir(tee),
        key=lambda nimi: [
            int(osa) if osa.isdigit() else osa.lower()
            for osa in re.split(r"(\d+)", nimi)
        ],
    ):
        taielik_tee = tee + "/" + pildi_nimi
        if os.path.isfile(taielik_tee):
            pildid.append(lae_pilt(taielik_tee, preserve_alpha))
    return pildid

class Animatsioon:
    def __init__(self, pildid, pilt_kestus=5, loop=True):
        self.pildid = pildid
        self.loop = loop
        self.pilt_kestus = pilt_kestus
        self.done = False
        self.kaader = 0

    def copy(self):
        return Animatsioon(self.pildid, self.pilt_kestus, self.loop)

    def update(self):
        if self.loop:
            self.kaader = (self.kaader + 1) % (self.pilt_kestus * len(self.pildid))
        else:
            self.kaader = min(self.kaader + 1, self.pilt_kestus * len(self.pildid) - 1)
            if self.kaader >= self.pilt_kestus * len(self.pildid) - 1:
                self.done = True



    def pilt(self):
        return self.pildid[int(self.kaader / self.pilt_kestus)]