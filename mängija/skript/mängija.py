import pygame
from koodifailid import muusika
from koodifailid import ruudukaart as ruudukaart

HITBOX_X_OFFSET = 8

class Fyysika:
    def __init__(self, mang, e_tyyp, pos, suurus):
        self.mang = mang
        self.e_tyyp = e_tyyp
        self.tyyp = e_tyyp
        self.tegevus = None
        self.pos = list(pos)
        self.suurus = suurus
        self.kiirus = [0, 0]
        self.kokkuporked = {'yles': False, 'alla': False, 'parem' : False, 'vasak' : False}

        self.action = ''
        self.anim_offset = (-3, 0)
        self.flip = False
        self.orb2_puudutud = set()
        self.lisa_tegevus('paigal_seisev')

    def rect(self):
        return pygame.Rect(self.pos[0] + HITBOX_X_OFFSET, self.pos[1], self.suurus[0], self.suurus[1])


    def lisa_tegevus(self, tegevus):
        if getattr(self, "tegevus", None) != tegevus:
            self.tegevus = tegevus
            self.animatsioon = self.mang.varad[self.tyyp + '/' + self.tegevus].copy()


    def kokkuporke_ruudud(self, entity_rect):
        kontrolli_positsioonid = (
            (entity_rect.left, entity_rect.top),
            (entity_rect.right - 1, entity_rect.top),
            (entity_rect.left, entity_rect.bottom - 1),
            (entity_rect.right - 1, entity_rect.bottom - 1),
        )
        ruudud = []
        for pos in kontrolli_positsioonid:
            ruudud.extend(self.mang.ruudu_kaart.fuusilised_ruudud_umberringi(pos))
        orb2_kokkuporked = self.mang.ruudu_kaart.orb2_kokkuporke_ruudud(entity_rect)
        self.orb2_puudutud.update(pos for pos, _ in orb2_kokkuporked)
        ruudud.extend(ruut for _, ruut in orb2_kokkuporked)

        return [ruut for ruut in ruudud if entity_rect.colliderect(ruut)]

    def update(self, liikumine=(0, 0)):
        self.orb2_puudutud.clear()
        for suund in self.kokkuporked:
            self.kokkuporked[suund] = False

        self.kiirus[1] = min(5, self.kiirus[1] + 0.1)
        liikumine_x = liikumine[0] + self.kiirus[0]
        liikumine_y = liikumine[1] + self.kiirus[1]

        self.pos[0] += liikumine_x
        entity_rect = self.rect()
        kokkuporked = self.kokkuporke_ruudud(entity_rect)
        if kokkuporked and liikumine_x > 0:
            self.kokkuporked['parem'] = True
            entity_rect.right = min(ruut.left for ruut in kokkuporked)
            self.pos[0] = entity_rect.x - HITBOX_X_OFFSET
            self.kiirus[0] = 0
        elif kokkuporked and liikumine_x < 0:
            self.kokkuporked['vasak'] = True
            entity_rect.left = max(ruut.right for ruut in kokkuporked)
            self.pos[0] = entity_rect.x - HITBOX_X_OFFSET
            self.kiirus[0] = 0

        self.pos[1] += liikumine_y
        entity_rect = self.rect()
        kokkuporked = self.kokkuporke_ruudud(entity_rect)
        if kokkuporked and liikumine_y > 0:
            self.kokkuporked['alla'] = True
            entity_rect.bottom = min(ruut.top for ruut in kokkuporked)
            self.pos[1] = entity_rect.y
            self.kiirus[1] = 0
        elif kokkuporked and liikumine_y < 0:
            self.kokkuporked['yles'] = True
            entity_rect.top = max(ruut.bottom for ruut in kokkuporked)
            self.pos[1] = entity_rect.y
            self.kiirus[1] = 0

        if liikumine_y >= 0 and self.kokkuporke_ruudud(entity_rect.move(0, 1)):
            self.kokkuporked['alla'] = True

        if liikumine[0] > 0:
            self.flip = False
        if liikumine[0] < 0:
            self.flip = True

        if self.tegevus != 'hüppamine' or self.kiirus[1] <= 0:
            self.animatsioon.update()

    def esitus(self, pind, nihe=(0, 0)):
        nihe_x, nihe_y = int(nihe[0]), int(nihe[1])
        pilt = self.animatsioon.pilt()
        pildi_y = self.pos[1] - nihe[1] + self.suurus[1] - pilt.get_height() + self.anim_offset[1]
        pind.blit(pygame.transform.flip(pilt, self.flip, False), (self.pos[0] - nihe[0] + self.anim_offset[0], pildi_y))
        #pind.blit(self.mang.varad["mangija"], (self.pos[0] - nihe_x, self.pos[1] - nihe_y))




class Mangija(Fyysika):
    KONDISE_KUNI_JOOKS = 20
    KONDI_KIIRUS = 1
    JOOKSMISE_KIIRUS = 2
    COYOTE_AEG = 8
    ORB_HAJUMINE = 20 # fade kaadrites
    ORB_NAHTAV = 120 # 2 sek (60fps)
    ORB_KORGUS = 2 # pikslites
    LOPU_ORBI_KOGUS = 7
    LOPU_VIIVITUS = 3 * 60
    RAPUTAMISE_AEG = 30

    def __init__(self, mang, pos, suurus):
        super().__init__(mang, "mangija", pos, suurus)
        self.ohu_aeg = 0
        self.liikumise_aeg = 0
        self.meditatsioon = False
        self.soomine_aktiivne = False
        self.soodud_kogus = 0
        self.orb_timer = 0
        self.lopp_aktiveeritud = False
        self.lopu_viivitus = 0
        self.lopp_animatsiooni_aktiivne = False

    def alusta_lopp(self):
        if self.soodud_kogus < self.LOPU_ORBI_KOGUS or self.lopp_aktiveeritud:
            return

        self.lopp_aktiveeritud = True
        self.lopu_viivitus = self.LOPU_VIIVITUS
        self.meditatsioon = True
        self.mang.liikumine[:] = [False, False]
        self.kiirus[:] = [0, 0]
        self.liikumise_aeg = 0

    def update(self, liikumine=(0, 0)):
        if self.lopp_aktiveeritud:
            if self.lopu_viivitus > 0:
                self.lopu_viivitus -= 1
                self.lisa_tegevus('palvetamine')
                self.animatsioon.update()
            elif self.lopp_animatsiooni_aktiivne:
                self.animatsioon.update()
                if self.animatsioon.done:
                    self.lopp_animatsiooni_aktiivne = False
                    self.mang.lopp_raputamise_aeg = self.mang.LOPU_RAPUTAMISE_AEG
            elif self.mang.lopp_raputamise_aeg is None:
                self.lopp_animatsiooni_aktiivne = True
                self.lisa_tegevus('lõpp')
                self.mang.raputamine = self.RAPUTAMISE_AEG
            muusika.sammud_heli(False, False)
            return

        if self.soomine_aktiivne:
            self.animatsioon.update()
            if self.animatsioon.done:
                self.soomine_aktiivne = False
                self.lisa_tegevus('paigal_seisev')
            muusika.sammud_heli(False, False)
            return

        if liikumine[0] != 0:
            self.liikumise_aeg += 1
            self.meditatsioon = False
        else:
            self.liikumise_aeg = 0

        if self.liikumise_aeg >= self.KONDISE_KUNI_JOOKS:
            liikumiskiirus = self.JOOKSMISE_KIIRUS
        else:
            liikumiskiirus = self.KONDI_KIIRUS
        super().update(liikumine=(liikumine[0] * liikumiskiirus, liikumine[1]))

        if self.orb2_puudutud:
            self.mang.raputamine = self.RAPUTAMISE_AEG
            self.soomine_aktiivne = True
            self.lisa_tegevus('soomine')
            muusika.söömine_heli()
            self.mang.ruudu_kaart.eemalda_orb2(self.orb2_puudutud)
            self.mang.liikumine[:] = [False, False]
            self.kiirus[0] = 0
            self.kiirus[1] = 0
            self.liikumise_aeg = 0
            self.meditatsioon = False
            muusika.sammud_heli(False, False)
            self.soodud_kogus += 1
            self.orb_timer = 160
            return

        self.ohu_aeg += 1
        if self.kokkuporked['alla']:
            self.ohu_aeg = 0

        if self.ohu_aeg > 4:
            self.lisa_tegevus('hüppamine')
        elif liikumine[0] != 0:
            if self.liikumise_aeg >= self.KONDISE_KUNI_JOOKS:
                self.lisa_tegevus('jooksmine')
            else:
                self.lisa_tegevus('kõndimine')
        elif self.meditatsioon:
            self.lisa_tegevus('palvetamine')
        else:
            self.lisa_tegevus('paigal_seisev')

        muusika.sammud_heli(
            self.kokkuporked['alla'] and liikumine[0] != 0,
            self.liikumise_aeg >= self.KONDISE_KUNI_JOOKS,
        )

    def hõõguva_ees(self):
        return self.mang.ruudu_kaart.hõõguv_ees(self.rect())

    def huppa(self):
        if self.ohu_aeg <= self.COYOTE_AEG:
            self.kiirus[1] = -3.5
            self.ohu_aeg = self.COYOTE_AEG + 1

    def esitus(self, pind, nihe=(0, 0)):
        super().esitus(pind, nihe)

        if self.orb_timer > 0:
            self.orb_timer -= 1
            pilt = self.mang.varad["orbi_punktid"][self.soodud_kogus - 1].copy()
            pilt.set_alpha(min(255, (160 - self.orb_timer) * 13, self.orb_timer * 13))
            pos = (self.rect().centerx - nihe[0], self.pos[1] - nihe[1] - 8)
            pind.blit(pilt, pilt.get_rect(center=pos))
