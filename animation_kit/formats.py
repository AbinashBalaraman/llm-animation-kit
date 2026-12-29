"""Bounded native artboards for authored stories. All sizes are (width, height)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Artboard:
    design: tuple[int, int]
    preview: tuple[int, int]
    final: tuple[int, int]
    storyboard: tuple[int, int]
    contact: tuple[int, int]


ARTBOARDS = {
    "landscape": Artboard((960, 540), (640, 360), (1280, 720), (400, 225), (320, 180)),
    "portrait": Artboard((540, 960), (360, 640), (720, 1280), (225, 400), (180, 320)),
    "square": Artboard((540, 540), (360, 360), (720, 720), (300, 300), (240, 240)),
}


def artboard(scene):
    # Archived v2 stories and all legacy v1 exercises are landscape.
    return ARTBOARDS[scene.get("format", "landscape")]
