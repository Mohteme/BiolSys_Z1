# quadtree.py

import math


class _Rectangle:
    """Axis-aligned bounding box used by the quadtree."""

    __slots__ = ("cx", "cy", "hw", "hh")

    def __init__(self, cx, cy, half_width, half_height):
        self.cx = cx
        self.cy = cy
        self.hw = half_width
        self.hh = half_height

    def contains(self, point):
        y, x = point
        return (self.cx - self.hw <= x <= self.cx + self.hw and
                self.cy - self.hh <= y <= self.cy + self.hh)

    def intersects_circle(self, center, radius):
        """Return True if this rectangle overlaps with a circle."""
        cy, cx = center
        # closest point on the rectangle to the circle center
        closest_x = max(self.cx - self.hw, min(cx, self.cx + self.hw))
        closest_y = max(self.cy - self.hh, min(cy, self.cy + self.hh))
        dx = cx - closest_x
        dy = cy - closest_y
        return (dx * dx + dy * dy) <= radius * radius


class QuadTree:
    """A simple 2-D quadtree for efficient radius queries.

    Coordinates follow the project convention: point = (y, x).
    """

    __slots__ = ("boundary", "capacity", "points", "divided",
                 "ne", "nw", "se", "sw")

    def __init__(self, boundary, capacity=64):
        """
        :param boundary: tuple (cx, cy, half_width, half_height)  — in x/y space
        :param capacity: max points per leaf before subdivision
        """
        if isinstance(boundary, tuple):
            boundary = _Rectangle(*boundary)
        self.boundary = boundary
        self.capacity = capacity
        self.points = []
        self.divided = False
        self.ne = self.nw = self.se = self.sw = None

    # ---- mutation ----

    def _subdivide(self):
        b = self.boundary
        hw = b.hw / 2
        hh = b.hh / 2
        self.ne = QuadTree(_Rectangle(b.cx + hw, b.cy - hh, hw, hh), self.capacity)
        self.nw = QuadTree(_Rectangle(b.cx - hw, b.cy - hh, hw, hh), self.capacity)
        self.se = QuadTree(_Rectangle(b.cx + hw, b.cy + hh, hw, hh), self.capacity)
        self.sw = QuadTree(_Rectangle(b.cx - hw, b.cy + hh, hw, hh), self.capacity)
        self.divided = True

    def insert(self, point):
        """Insert a point (y, x) into the tree. Returns True on success."""
        if not self.boundary.contains(point):
            return False

        if not self.divided:
            if len(self.points) < self.capacity or self.boundary.hw < 0.01:
                self.points.append(point)
                return True
            self._subdivide()
            # re-insert existing points into children
            for p in self.points:
                (self.ne.insert(p) or self.nw.insert(p) or
                 self.se.insert(p) or self.sw.insert(p))
            self.points = []

        return (self.ne.insert(point) or self.nw.insert(point) or
                self.se.insert(point) or self.sw.insert(point))


    # ---- query ----

    def query_radius(self, center, radius):
        """Return all stored points within *radius* of *center* (y, x)."""
        found = []
        self._query_radius(center, radius, found)
        return found

    def _query_radius(self, center, radius, found):
        if not self.boundary.intersects_circle(center, radius):
            return

        r2 = radius * radius
        cy, cx = center
        for p in self.points:
            py, px = p
            if (px - cx) ** 2 + (py - cy) ** 2 <= r2:
                found.append(p)

        if self.divided:
            self.ne._query_radius(center, radius, found)
            self.nw._query_radius(center, radius, found)
            self.se._query_radius(center, radius, found)
            self.sw._query_radius(center, radius, found)
