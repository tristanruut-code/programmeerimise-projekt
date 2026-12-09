import array
import pygame
import wave

pygame.mixer.init()

pygame.mixer.music.load("heli/muusika/taustamuusika.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

_SAMMUDE_KANAL = pygame.mixer.Channel(0)


def lae_sammude_helid():
    with wave.open("heli/muusika/Footsteps.wav", "rb") as fail:
        proovid = array.array("h")
        proovid.frombytes(fail.readframes(fail.getnframes()))

    for i in range(len(proovid)):
        proovid[i] = int(proovid[i] * 1.5)

    kõnni_heli = pygame.mixer.Sound(buffer=proovid.tobytes())

    kiired_proovid = array.array("h")
    for i in range(0, len(proovid), 6):
        kiired_proovid.extend(proovid[i:i + 4])

    jooksmise_heli = pygame.mixer.Sound(buffer=kiired_proovid.tobytes())
    return kõnni_heli, jooksmise_heli


_KÕNNI_HELI, _JOOKSMISE_HELI = lae_sammude_helid()


def sammud_heli(aktiivne, jookseb=False):
    if aktiivne:
        heli = _JOOKSMISE_HELI if jookseb else _KÕNNI_HELI
        if _SAMMUDE_KANAL.get_sound() != heli:
            _SAMMUDE_KANAL.play(heli, loops=-1)
    else:
        _SAMMUDE_KANAL.stop()
