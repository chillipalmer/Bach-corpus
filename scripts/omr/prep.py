"""Turn a BLB page photograph into a clean page image for OMR.

The BLB scans are photographs of the open volume: dark background, a strip of the facing page and a
library banner. We keep the largest bright region (the page), trim a small margin, convert to
greyscale and scale to a target width (default 2500 px, roughly the 300 dpi of the pilot images).
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageOps


def _longest_run(mask: np.ndarray) -> tuple[int, int]:
    best, start, cur = (0, 0), None, 0
    for i, v in enumerate(list(mask) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start > best[1] - best[0]:
                best = (start, i)
            start = None
    return best


def crop_page(im: Image.Image, width: int = 2500) -> Image.Image:
    from PIL import ImageFilter
    g = ImageOps.grayscale(im)
    k = 8  # work on a small, blurred copy so that the printed music does not break the paper region
    small = g.resize((g.width // k, g.height // k)).filter(ImageFilter.MaxFilter(9))
    a = np.asarray(small, dtype=np.float32)
    h, w = a.shape
    bright = a > 150
    c0, c1 = _longest_run(bright[int(h * .2):int(h * .8)].mean(axis=0) > 0.6)
    r0, r1 = _longest_run(bright[:, c0:c1].mean(axis=1) > 0.6)
    c0, c1, r0, r1 = c0 * k, c1 * k, r0 * k, r1 * k
    pad_c, pad_r = int((c1 - c0) * 0.01), int((r1 - r0) * 0.01)
    box = (c0 + pad_c, r0 + pad_r, c1 - pad_c, r1 - pad_r)
    page = g.crop(box)
    if page.width > width:
        page = page.resize((width, round(page.height * width / page.width)), Image.LANCZOS)
    return page
