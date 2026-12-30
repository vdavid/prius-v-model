"""
Gears with true involute teeth, for the assemblies' Blender scripts. All drawn around z, in mm, in Geo from kit.py.

A `Gear` knows its teeth in the plane across its axis. Its angles count from x toward y. `mate` and `inside` say how a second gear has to
be turned so that its teeth meet the first one's, and `shifts` finds the teeth's shape when a shaft distance isn't the plain one.
"""
import math

from kit import Geo


def inv(angle):
    return math.tan(angle) - angle


def across(normal, helix):
    """Module and pressure angle (20 degrees along the tooth) seen across the axis, for a module along the tooth and a helix in degrees."""
    c = math.cos(math.radians(helix))
    return normal / c, math.atan(math.tan(math.radians(20)) / c)


def helix_for(normal, module):
    """The helix in degrees that makes a standard module as big as `module` across the axis."""
    return math.degrees(math.acos(normal / module))


def shifts(teeth, others, module, pressure, distance, internal=False):
    """How far both gears' profiles are shifted together, in modules, to touch at this shaft distance. For a ring: the ring's less the planet's."""
    total = others - teeth if internal else teeth + others
    work = math.acos(module * total / 2 * math.cos(pressure) / distance)
    return total * (inv(work) - inv(pressure)) / (2 * math.tan(pressure))


class Gear:
    """
    `module` and `pressure` (radians) are across the axis, `normal` is the module along the tooth, `shift` moves the profile outward, in
    modules across. `play` makes each tooth thinner, in mm. `ring`: teeth inside, and then the outline is that of the space around them.
    `at` is where the middle of a tooth is, or of a gap for a ring, in radians.
    """

    def __init__(self, teeth, module, pressure, normal, shift=0.0, play=0.05, ring=False, at=0.0, helix=0.0):
        self.teeth, self.ring, self.at = teeth, ring, at
        self.pitch, self.base = module * teeth / 2, module * teeth / 2 * math.cos(pressure)
        self.pressure = pressure
        # Half a tooth's angle where the pitch circle cuts it. A ring's gap gets wider by the play instead.
        self.half = (math.pi / 2 + 2 * shift * math.tan(pressure)) / teeth + (play if ring else -play) / 2 / self.pitch
        up, down = (1.2, 1.0) if ring else (1.0, 1.2)
        self.tip = self.pitch + module * shift + normal * up
        self.root = self.pitch + module * shift - normal * down
        self.twist = math.tan(math.radians(helix)) / self.pitch  # radians per mm

    def side(self, radius):
        """Half a tooth's angle at a radius."""
        flank = math.acos(min(1, self.base / radius))
        return self.half + inv(self.pressure) - inv(flank)

    def outline(self, turn=0.0, steps=6):
        """All teeth as [radius, angle], counterclockwise."""
        low = max(self.base, self.root)
        radii = [low + (self.tip - low) * k / steps for k in range(steps + 1)]
        # No tooth ends in a knife's edge.
        radii = [r for r in radii if self.side(r) > 0.1 / r]
        out = []
        for k in range(self.teeth):
            mid = self.at + turn + 2 * math.pi * k / self.teeth
            foot = self.side(low)
            deep = foot + min(0.25 * (math.pi / self.teeth - foot), 0.3 / self.root) if self.root < low - 1e-6 else None
            rise = [(r, -self.side(r)) for r in radii]
            if deep is not None:
                rise = [(self.root, -deep), *rise]
            out += [(r, mid + a) for r, a in rise] + [(r, mid - a) for r, a in reversed(rise)]
        return out

    def mate(self, teeth, way):
        """`at` for a gear with outside teeth whose middle lies in the direction `way`, radians."""
        return way + math.pi + math.pi / teeth - (self.at - way) * self.teeth / teeth

    def inside(self, ring_teeth, way):
        """`at` for the ring around this planet, which lies in the direction `way` from the ring's middle."""
        return way + (self.at - way) * self.teeth / ring_teeth


def helical(geo, mat, gear, z0, z1, other, place, hand=1, rows=8, middle=None, caps=(True, True)):
    """
    The toothed part of a gear from z0 to z1, closed to a circle of radius `other`: the hole of a gear, or the outside of a ring. Where it's
    open, a `revolve` with None can go on. `middle` is the height where the teeth stand as `gear.at` says, and `hand` 1 leans them like a
    right-hand thread.
    """
    geo.details.update(['teeth'])
    middle = (z0 + z1) / 2 if middle is None else middle
    verts, faces = [], []
    n = len(gear.outline())
    for k in range(rows + 1):
        z = z0 + (z1 - z0) * k / rows
        verts += [(r * math.cos(a), r * math.sin(a), z) for r, a in gear.outline(hand * gear.twist * (z - middle))]
    for row in range(rows):
        for i in range(n):
            j = (i + 1) % n
            quad = (row * n + i, row * n + j, (row + 1) * n + j, (row + 1) * n + i)
            faces.append(quad[::-1] if gear.ring else quad)
    geo.put(Geo().add(verts, faces, mat, sharp=35), place)
    for z, wanted, up in ((z0, caps[0], False), (z1, caps[1], True)):
        if not wanted:
            continue
        rim = gear.outline(hand * gear.twist * (z - middle))
        flat = [(r * math.cos(a), r * math.sin(a), z) for r, a in rim] + [(other * math.cos(a), other * math.sin(a), z) for _, a in rim]
        strip = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        # Seen from above, the strip from the teeth to a hole inside them runs the other way around than one to a rim outside.
        geo.put(Geo().add(flat, [q if up == gear.ring else q[::-1] for q in strip], mat, [(0, 0, 1 if up else -1)] * (2 * n)), place)
    return geo


def bevel(geo, mat, teeth, others, outer, inner, place, at=0.0, play=0.05, steps=5):
    """
    A straight bevel gear for shafts at a right angle, with the point where both axes meet at z = 0, and its teeth at z > 0. `outer` and `inner`
    are how far its teeth reach from that point. Its tooth shape is that of a flat gear rolled onto the cone's back, as gear books do it.
    """
    geo.details.update(['teeth'])
    cone = math.atan(teeth / others)
    module = 2 * outer * math.sin(cone) / teeth
    flat = teeth / math.cos(cone)
    gear = Gear(1, module, math.radians(20), module)
    gear.pitch, gear.base = module * flat / 2, module * flat / 2 * math.cos(math.radians(20))
    gear.half = math.pi / 2 / flat - play / 2 / gear.pitch
    gear.tip, gear.root = gear.pitch + module * 0.9, gear.pitch - module * 1.1
    one = gear.outline(steps=steps)
    rim = []
    for k in range(teeth):
        # What's an angle on the flat gear is a wider one around the cone's axis.
        rim += [(cone + (r - gear.pitch) / outer, at + 2 * math.pi * k / teeth + a / math.cos(cone)) for r, a in one]
    n = len(rim)
    verts = [(far * math.sin(p) * math.cos(a), far * math.sin(p) * math.sin(a), far * math.cos(p)) for far in (inner, outer) for p, a in rim]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    # The normals show outward, from the axis: the far end is the lower one of a cone that opens upward.
    geo.put(Geo().add(verts, [f[::-1] if (outer - inner) * math.cos(cone) < 0 else f for f in faces], mat, sharp=35), place)
    return geo, cone, module


def crossing(one, two, distance, turn_one=0.0, turn_two=0.0, way=0.0):
    """How deep two gears' outlines cut into each other across the axis, in mm. `two` lies in the direction `way`; for a ring, `one` is inside it."""
    def deep(points, gear, turn, origin):
        worst = 0
        for x, y in points:
            x, y = x - origin[0], y - origin[1]
            r = math.hypot(x, y)
            low, high = (gear.root, gear.tip)
            if not low < r < high or r < gear.base:
                continue
            step = 2 * math.pi / gear.teeth
            off = abs((math.atan2(y, x) - gear.at - turn + step / 2) % step - step / 2)
            inside = (off - gear.side(r) if gear.ring else gear.side(r) - off) * r * math.cos(math.acos(gear.base / r))
            worst = max(worst, inside)
        return worst

    there = (distance * math.cos(way), distance * math.sin(way))
    flat = lambda gear, turn, o: [(o[0] + r * math.cos(a), o[1] + r * math.sin(a)) for r, a in gear.outline(turn, 16)]
    a, b = ((0, 0), there) if not two.ring else (there, (0, 0))
    return max(deep(flat(one, turn_one, a), two, turn_two, b), deep(flat(two, turn_two, b), one, turn_one, a))
