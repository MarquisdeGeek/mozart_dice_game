import pygame
import tempfile


class Playback:

    pygame.init()
    pygame.mixer.init()


    @staticmethod
    def start(stream):
        Playback.stop()

        with tempfile.NamedTemporaryFile(delete=True, suffix=".mid") as tmp:
            midi_file = tmp.name
            stream.write('midi', fp=midi_file)
            pygame.mixer.music.load(midi_file)
            pygame.mixer.music.play()


    @staticmethod
    def stop():
        pygame.mixer.music.stop()


    @staticmethod
    def is_playing():
        return pygame.mixer.music.get_busy()

