"""Surface wear for the island rigs, in the same rest coordinates as their parts."""
import numpy as np

from figure import Rig, capsule, ellipsoid, minus, union
from kit import hash2, pick


def mottled(shades, seed, size=4):
    """Broken patches of oxidation or weathered hide with a finer grain on top."""
    def paint(x, y, z, pose):
        fleck = hash2(np.floor(x) + 71*np.floor(z), np.floor(y), seed)
        u = (x + 0.35*z)/size
        v = (y + 0.25*x)/size
        w = (z - 0.15*y)/size
        broad = hash2(np.floor(u + 0.22*fleck) + 37*np.floor(w), np.floor(v), seed + 1)
        fine = hash2(np.floor(2.3*u) + 59*np.floor(2.3*w), np.floor(2.3*v), seed + 2)
        return pick(shades, 0.53*broad + 0.28*fine + 0.19*fleck)
    return paint


def _worn(material, recess, rim, dark, edge):
    def paint(x, y, z, pose):
        base = material(x, y, z, pose) if callable(material) else material
        # A broken glint along the lip, with the deepest part in shadow.
        glint = rim(x, y, z) & (hash2(np.floor(x) + 37*np.floor(z), np.floor(y), 71) > 0.32)
        return np.where(recess(x, y, z), dark, np.where(glint, edge, base))
    return paint


class SeasonedRig(Rig):
    """Carve only the intended bone. A moving limb cannot cut into its neighbour."""
    def _cut(self, bone, shape, dark, edge):
        core, recess, rim = (shape(grow) for grow in (0, 0.85, 1.65))
        lo, hi = rim.box
        for i, (key, part, material, when) in enumerate(self.parts):
            if key != bone or np.any(part.box[1] < lo) or np.any(part.box[0] > hi):
                continue
            self.parts[i] = key, minus(part, core), _worn(material, recess, rim, dark, edge), when

    def gouge(self, bone, points, width, dark, edge):
        """A continuous blade cut through all overlapping plates on a bone."""
        def slit(grow):
            return union(*(capsule(a, b, width + grow) for a, b in zip(points, points[1:])))
        self._cut(bone, slit, dark, edge)

    def chip(self, bone, at, radii, dark, edge):
        """An impact crater or a notch on a broken edge."""
        radii = np.broadcast_to(radii, (3,))
        self._cut(bone, lambda grow: ellipsoid(at, radii + grow), dark, edge)
