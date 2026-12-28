"""Load the part illustrations (ECU, turbo, ...) as clean RGBA cut-outs, scaled to a target height."""
import os, functools
import numpy as np
from PIL import Image
from import_cars import remove_bg

HERE = os.path.dirname(os.path.abspath(__file__))


@functools.lru_cache(None)
def part_src(name):
    im = Image.open(os.path.join(HERE, 'cars_src', f'{name}.png'))
    im = remove_bg(im)
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] < 25, 0, a[..., 3])
    im = Image.fromarray(a)
    bb = im.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox()
    return im.crop(bb)


@functools.lru_cache(None)
def part(name, h=None, w=None):
    im = part_src(name)
    if w is not None:
        k = w / im.width
    else:
        k = h / im.height
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
