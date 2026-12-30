"""
What's meant to touch, for clash.py and cross.py: a build's `MEANT` is a list of pairs of how two names start.

`look-` and `@right` don't count. A `$` at the end means the whole name: 'battery-12v$' isn't 'battery-12v-tray'. `''` is everything in the
same assembly, and only what clamps, seals, or holds may have it. **A hose names its ports, and a box what's in it.** When hoses were meant against
everything, eight ran through a fan, its frame, or each other, and nobody was told.
"""
HOLDS = ('bolt', 'screw', 'nut', 'clamp', 'seal', 'gasket', 'clip', 'bearing', 'cushion')


def is_one(name, start):
    name = name.removesuffix('@right')
    if start.endswith('$'):
        return start[:-1].removeprefix('look-') == name.removeprefix('look-')
    bare = start.removeprefix('look-')
    return name.startswith(start) or bool(bare) and name.removeprefix('look-').startswith(bare)


def fits(pair, a, b):
    x, y = pair
    return is_one(a, x) and is_one(b, y) or is_one(b, x) and is_one(a, y)


def too_wide(pair):
    """Whether it allows everything for something that isn't there to hold others."""
    return not all(pair) and not any(word in ''.join(pair) for word in HOLDS)
