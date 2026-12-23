import pygame
import math
import random
from time import time
from pathlib import Path
from pypresence.types import ActivityType, StatusDisplayType
from pypresence.presence import Presence

pygame.init()
screen: pygame.Surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
clock = pygame.time.Clock()
running: bool = True

RPC_ENABLE = True
if RPC_ENABLE:
    client_id: str = "1585099952718086270"
    RPC = Presence(client_id)
    RPC.connect()

    epoch = int(time() * 1000)

    # We want to have been playing for 2 - 3 hours at the start
    offset = int((2 + random.random()) * 60 * 60 * 1000)
    epoch = epoch - offset

    RPC.update(
        name="Frog Eater 8000",
        activity_type=ActivityType.PLAYING,
        status_display_type=StatusDisplayType.NAME,
        large_image="images_res",
        start=epoch,
        state="In a party",
        # large_text="",
        party_id="frog",
        party_size=[1,5],
        buttons=[{"label": "Join", "url": "https://github.com/MrShwhale/frog-eater-8000"}],
    )

counter_font = pygame.font.SysFont(None, 40)
too_many_font = pygame.font.SysFont(None, 64)
munch_sound = pygame.mixer.Sound(str(Path(__file__).parent / "munch-sound-effect.mp3"))

class Frog:
    def __init__(self, screen_size: tuple[int, int]) -> None:
        photo_dir = Path(__file__).parent / "pics"
        photos = list(photo_dir.glob("*.png"))

        self.image: pygame.Surface = pygame.image.load(str(random.choice(photos))).convert()
        self.rect: pygame.Rect = self.image.get_rect()
        self.rect.topleft = (
            random.randint(0, max(0, screen_size[0] - self.rect.width)),
            random.randint(0, max(0, screen_size[1] - self.rect.height)),
        )
        self.position: tuple[int, int] = self.rect.topleft

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.image, self.rect)

consumed: int = 0
frogs: list[Frog] = []
TOO_MANY: int = 25;
millis_since_spawn: int = 0

get_spawn_time = lambda n: 20 / (10 + n)

def spawn_frog():
    frog = Frog(screen.get_size())
    frogs.append(frog)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            frogs.clear()
            consumed = 0
            millis_since_spawn = 0
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and len(frogs) < TOO_MANY:
            for frog in reversed(frogs):
                if frog.rect.collidepoint(event.pos):
                    frogs.remove(frog)
                    consumed += 1
                    munch_sound.play()
                    break

    screen.fill("lightblue")

    time_to_spawn = 1000 * get_spawn_time(consumed)
    if len(frogs) < TOO_MANY:
        millis_since_spawn += clock.get_time()
        if millis_since_spawn >= time_to_spawn or len(frogs) == 0:
            millis_since_spawn = 0
            spawn_frog()

    for frog in frogs:
        frog.draw(screen)

    consumed_label = counter_font.render(f"Consumed: {consumed}", True, "black")
    screen.blit(consumed_label, (12, 12))

    if len(frogs) >= TOO_MANY:
        too_many_label = too_many_font.render("Too many frogs!", True, "red")
        too_many_rect = too_many_label.get_rect(center=(screen.get_width() // 2, 80))
        screen.blit(too_many_label, too_many_rect)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
