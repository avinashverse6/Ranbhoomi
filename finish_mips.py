"""Offline roughness filtering for packed normal XY, AO, perceptual roughness."""
import numpy as np
from PIL import Image

def levels(channels):
    size = channels[0].width
    assert size & (size - 1) == 0 and all(c.size == (size, size) for c in channels)
    yield Image.merge('RGBA', channels).tobytes()
    # Match the shader's normal strength. Unresolved variation broadens
    # the lobe. Use a bounded slope variance estimate, not a measured BRDF.
    x, y = [(np.asarray(c, dtype=np.float32) / 127.5 - 1) * .76 for c in channels[:2]]
    r = np.asarray(channels[3], dtype=np.float32) / 255
    moments = [Image.fromarray(a) for a in (x, y, x*x+y*y, r**4)]
    while size > 1:
        size //= 2
        def shrink(c):
            return c.resize((size, size), Image.Resampling.BILINEAR)
        mx, my, mean_square, width = [np.asarray(shrink(c)) for c in moments]
        variance = np.clip(mean_square - mx*mx - my*my, 0., .12)
        rough = np.minimum(1., width + variance * .5)**.25
        alpha = Image.fromarray(np.rint(255*rough).astype('uint8'))
        yield Image.merge('RGBA', [*map(shrink, channels[:3]), alpha]).tobytes()
