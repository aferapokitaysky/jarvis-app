import math


def pinch_dist(lm, a: int, b: int) -> float:
    return math.hypot(lm[a].x - lm[b].x, lm[a].y - lm[b].y)


def is_ok_sign(lm) -> bool:
    return pinch_dist(lm, 4, 8) < 0.05 and lm[12].y < lm[10].y


def is_fist(lm) -> bool:
    return lm[8].y > lm[6].y and lm[12].y > lm[10].y


def is_peace(lm) -> bool:
    return lm[8].y < lm[6].y and lm[12].y < lm[10].y and lm[16].y > lm[14].y


def is_open_palm(lm) -> bool:
    tips = (8, 12, 16, 20)
    bases = (6, 10, 14, 18)
    extended = sum(1 for t, b in zip(tips, bases) if lm[t].y < lm[b].y)
    return extended >= 3 and pinch_dist(lm, 4, 8) > 0.08


def is_pinch(lm) -> bool:
    return pinch_dist(lm, 4, 8) < 0.04
