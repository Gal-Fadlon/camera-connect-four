from tempfile import TemporaryDirectory
from pathlib import Path
from threading import Lock

lock = Lock()


def announce(message):
    from gtts import gTTS
    import pygame

    with lock, TemporaryDirectory() as directory:
        filename = str(Path(directory) / "move.mp3")
        gTTS(text=message, lang="en").save(filename)
        pygame.mixer.init()
        try:
            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        finally:
            pygame.mixer.quit()
