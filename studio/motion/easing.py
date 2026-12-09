"""Mathematical Easing Functions & Spring Physics for Motion Graphics.

Implements standard CSS / After Effects / Movis easing curves:
- Linear
- Ease In / Ease Out / Ease In Out (Quad, Cubic, Quart, Quint, Sine, Expo, Circ)
- Spring / Elastic Overshoot
- Bounce
"""

from __future__ import annotations

import math
from typing import Callable


def linear(t: float) -> float:
    return max(0.0, min(1.0, t))


def ease_in_quad(t: float) -> float:
    t = linear(t)
    return t * t


def ease_out_quad(t: float) -> float:
    t = linear(t)
    return t * (2.0 - t)


def ease_in_out_quad(t: float) -> float:
    t = linear(t)
    return 2.0 * t * t if t < 0.5 else -1.0 + (4.0 - 2.0 * t) * t


def ease_in_cubic(t: float) -> float:
    t = linear(t)
    return t * t * t


def ease_out_cubic(t: float) -> float:
    t = linear(t)
    t -= 1.0
    return t * t * t + 1.0


def ease_in_out_cubic(t: float) -> float:
    t = linear(t)
    return 4.0 * t * t * t if t < 0.5 else (t - 1.0) * (2.0 * t - 2.0) * (2.0 * t - 2.0) + 1.0


def ease_out_expo(t: float) -> float:
    t = linear(t)
    return 1.0 if t >= 1.0 else 1.0 - math.pow(2.0, -10.0 * t)


def ease_out_back(t: float, s: float = 1.70158) -> float:
    """Overshoot easing: pops slightly past 1.0 and settles back."""
    t = linear(t)
    t -= 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0


def ease_out_bounce(t: float) -> float:
    """Physical bounce impact easing (ideal for forensic stamp slams)."""
    t = linear(t)
    if t < (1.0 / 2.75):
        return 7.5625 * t * t
    elif t < (2.0 / 2.75):
        t -= 1.5 / 2.75
        return 7.5625 * t * t + 0.75
    elif t < (2.5 / 2.75):
        t -= 2.25 / 2.75
        return 7.5625 * t * t + 0.9375
    else:
        t -= 2.625 / 2.75
        return 7.5625 * t * t + 0.984375


def interpolate(val_start: float, val_end: float, progress: float, easing_fn: Callable[[float], float] = ease_out_cubic) -> float:
    """Interpolate between start and end values with an easing function."""
    factor = easing_fn(progress)
    return val_start + (val_end - val_start) * factor

