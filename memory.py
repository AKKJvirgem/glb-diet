"""RGBA8 reference cost, including every level down to 1x1."""


def smaller(w, h):
    return max(1, w // 2), max(1, h // 2)


def cost(w, h):
    if any(type(n) is not int or n <= 0 for n in (w, h)):
        raise ValueError('Expected positive integer dimensions')
    total = 0
    while True:
        total += w * h * 4
        if w == h == 1:
            return total
        w, h = smaller(w, h)
