import sys
import pygame
from mängija.skript.mängija import Fyysika, Mangija
from koodifailid.kommud import lae_pilt, lae_pildid, Animatsioon
from koodifailid.ruudukaart import  Ruudukaart
from koodifailid.parallaks import ParallaksKiht
import koodifailid.muusika
import random

UDU_ALGUS = pygame.Color(50, 58, 94)
UDU_LOPP = pygame.Color(235, 150, 35)

LEVEL_ALGUS = pygame.Vector2(131, 144)
LEVEL_LOPP = pygame.Vector2(2989, -1036)

class Mang:
    LOPU_RAPUTAMISE_AEG = 3 * 60
    LOPU_MUSTAKS_HAJUMISE_AEG = 2 * 60

    def __init__(self):
        pygame.init()

        pygame.display.set_caption("Mäng")

        self.ekraan = pygame.display.set_mode((640*2, 360*2))
        self.mustakiht = pygame.Surface(self.ekraan.get_size())
        self.mustakiht.fill((0, 0, 0))
        self.kuva = pygame.Surface((320, 180))
        self.kell = pygame.time.Clock()
        self.liikumine = [False, False]
        self.lopp_raputamise_aeg = None
        self.lopp_hajumise_aeg = 0

        self.varad = {
            #"dekoratsioonid": lae_pildid("tee_piltideni") # dekoratsioonide jaoks
            "korter_punane": lae_pildid("keskkond/korterid/punane"), # korterite ruudud
            "korter_sinine": lae_pildid("keskkond/korterid/sinine"),
            "korter_klaas": lae_pildid("keskkond/korterid/klaas"),
            "tee": lae_pildid("keskkond/tee"), # tee erinevad ruudud
            "veetorn": lae_pildid("keskkond/propid/veetorn"),
            "veetorn_fuusiline": lae_pildid("keskkond/propid/veetorn/fuusiline"),
            "propid": lae_pildid("keskkond/propid"),
            "tootorn_fuusiline": lae_pildid("keskkond/propid/fuusiline"),
            "mangija": lae_pilt("mängija/vara/paigal_seisev/Sprite-0003.png"),
            "mangija/paigal_seisev": Animatsioon(lae_pildid("mängija/vara/paigal_seisev"), pilt_kestus=6),
            "mangija/kõndimine": Animatsioon(lae_pildid("mängija/vara/kõndimine"), pilt_kestus=6),
            "mangija/jooksmine": Animatsioon(lae_pildid("mängija/vara/jooksmine"), pilt_kestus=4),
            "mangija/hüppamine": Animatsioon(lae_pildid("mängija/vara/hüppamine"), pilt_kestus=10),
            "mangija/palvetamine": Animatsioon(
                [lae_pilt(f"mängija/vara/palvetamine/praying{i}.png") for i in range(1, 15)],
                pilt_kestus=6,
                loop=False,
            ),
            "mangija/lõpp": Animatsioon(
                lae_pildid("mängija/vara/lõpp"),
                pilt_kestus=4,
                loop=False,
            ),
            "mangija/soomine": Animatsioon(
                [
                    lae_pilt(f"mängija/vara/soomine/soomine{i}.png", preserve_alpha=True)
                    for i in range(1, 33)
                ],
                pilt_kestus=4,
                loop=False,
            ),
            "nupud": lae_pildid("kasutajaliides/nupud"),
            "orb2": Animatsioon(lae_pildid("keskkond/orb2", preserve_alpha=True), pilt_kestus=8),
            "hõõguv": Animatsioon(
                lae_pildid("keskkond/hõõguv", preserve_alpha=True),
                pilt_kestus=5,
            ),
            "poosad": lae_pildid("keskkond/vegetatsioon/poosad"),
            "puu": lae_pildid("keskkond/vegetatsioon/puu"),
            "orbi_punktid": lae_pildid("mängija/vara/orbi_punktid"),
        }

        self.mangija = Mangija(self, (131, 144), (16, 28))

        self.ruudu_kaart = Ruudukaart(self, ruudu_suurus=16)
        try:
            self.ruudu_kaart.lae("linn.json")
        except FileNotFoundError:
            pass

        self.kerimine = [0, 0]

        self.taust = [
            ParallaksKiht(lae_pilt("keskkond/taust/tagumine.png"), 0.15, 0.05, alus_y=-150),
            ParallaksKiht(lae_pilt("keskkond/taust/keskmine.png"), 0.4, 0.15, alus_y=-150),
            ParallaksKiht(lae_pilt("keskkond/taust/eesmine.png"), 0.7, 0.3, alus_y=-140),
        ]

        self.udu = pygame.Surface(self.kuva.get_size())
        self.udu.fill((50, 58, 94))
        self.udu.set_alpha(130)

        self.raputamine = 0 # Suurenda seda et screenshake toole hakkaks

    def kaivita(self):
        while True:
            for sundmus in pygame.event.get():
                if sundmus.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if sundmus.type == pygame.KEYDOWN:
                    if not self.mangija.lopp_aktiveeritud and not self.mangija.soomine_aktiivne:
                        if sundmus.key == pygame.K_a:
                            self.liikumine[0] = True
                        if sundmus.key == pygame.K_d:
                            self.liikumine[1] = True
                        if sundmus.key == pygame.K_w:
                            self.mangija.huppa()
                    if (
                        sundmus.key == pygame.K_m
                        and self.mangija.hõõguva_ees()
                        and self.mangija.soodud_kogus >= self.mangija.LOPU_ORBI_KOGUS
                        and not self.mangija.soomine_aktiivne
                    ):
                        self.mangija.alusta_lopp()
                if sundmus.type == pygame.KEYUP:
                    if sundmus.key == pygame.K_a:
                        self.liikumine[0] = False
                    if sundmus.key == pygame.K_d:
                        self.liikumine[1] = False

            if self.lopp_raputamise_aeg is not None:
                if self.lopp_raputamise_aeg > 0:
                    self.lopp_raputamise_aeg -= 1
                    if self.lopp_raputamise_aeg == 0:
                        self.raputamine = 0
                else:
                    self.lopp_hajumise_aeg = min(
                        self.lopp_hajumise_aeg + 1,
                        self.LOPU_MUSTAKS_HAJUMISE_AEG,
                    )
            
            # Aseta renderimis jerjekorras asjad, taust koige enne ja asjad selle peale, jne.
            self.kerimine[0] += (self.mangija.rect().centerx - self.kuva.get_width() / 2 - self.kerimine[0]) / 30
            self.kerimine[1] += (self.mangija.rect().centery - self.kuva.get_height() / 2 - self.kerimine[1]) / 30
            render_nihe = (int(self.kerimine[0]), int(self.kerimine[1]))

            self.kuva.fill((50, 58, 94))
            for kiht in self.taust:
                kiht.render(self.kuva, render_nihe)
            self.uuenda_udu()
            self.kuva.blit(self.udu, (0, 0))
            self.varad["orb2"].update()
            self.varad["hõõguv"].update()
            self.ruudu_kaart.render(self.kuva, nihe=render_nihe)

            self.mangija.update((self.liikumine[1] - self.liikumine[0], 0))
            self.mangija.esitus(self.kuva, nihe=render_nihe)

            if (
                self.mangija.lopp_animatsiooni_aktiivne
                or self.lopp_raputamise_aeg is not None
                and self.lopp_raputamise_aeg > 0
            ) and self.raputamine <= 0:
                self.raputamine = self.mangija.RAPUTAMISE_AEG

            raputamis_nihe = (0, 0)
            if self.raputamine > 0:
                suurus = self.raputamine // 2 + 1
                raputamis_nihe = (random.randint(-suurus, suurus), random.randint(-suurus, suurus))
                self.raputamine -= 1
            
            self.ekraan.fill((0, 0, 0))
            self.ekraan.blit(pygame.transform.scale(self.kuva, self.ekraan.get_size()), raputamis_nihe)
            if self.lopp_hajumise_aeg > 0:
                self.mustakiht.set_alpha(
                    round(255 * self.lopp_hajumise_aeg / self.LOPU_MUSTAKS_HAJUMISE_AEG)
                )
                self.ekraan.blit(self.mustakiht, (0, 0))
            pygame.display.update()
            self.kell.tick(60)
    
    def uuenda_udu(self):
        suund = LEVEL_LOPP - LEVEL_ALGUS
        t = (pygame.Vector2(self.mangija.pos) - LEVEL_ALGUS).dot(suund) / suund.length_squared()
        t = max(0.0, min(1.0, t))
        self.udu.fill(UDU_ALGUS.lerp(UDU_LOPP, t))
        self.udu.set_alpha(round(94 - 35 * t))


Mang().kaivita()
