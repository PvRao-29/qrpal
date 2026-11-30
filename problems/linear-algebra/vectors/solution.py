"""Dot product, norm, angle, and projection onto a line.

    dot(u, v) = sum_i u_i v_i            norm(u) = sqrt(dot(u, u))

The law of cosines applied to the triangle with sides u, v and u - v gives

    |u - v|^2 = |u|^2 + |v|^2 - 2 |u| |v| cos(theta)

and expanding the left side as dot(u - v, u - v) = |u|^2 + |v|^2 - 2 dot(u, v) shows

    dot(u, v) = |u| |v| cos(theta)   =>   cos(theta) = dot(u, v) / (|u| |v|)

Projection onto the line through a: minimise |y - c a|^2 = |y|^2 - 2 c dot(a, y) + c^2 dot(a, a) over c.
The derivative vanishes at c = dot(a, y) / dot(a, a), so the closest point is c a. What is left, y - c a, is
perpendicular to a: dot(a, y - c a) = dot(a, y) - c dot(a, a) = 0.

Time O(n), space O(n) for the vector outputs.
"""
import math


def dot(u, v) -> float:
    return sum(a * b for a, b in zip(u, v))


def norm(u) -> float:
    return math.sqrt(dot(u, u))


def cosine(u, v):
    nu, nv = norm(u), norm(v)
    if nu == 0 or nv == 0:
        return None
    return dot(u, v) / (nu * nv)


def project_onto(y, a):
    aa = dot(a, a)
    if aa == 0:
        return None
    c = dot(a, y) / aa
    return [c * ai for ai in a]


def orthogonal_part(y, a):
    p = project_onto(y, a)
    if p is None:
        return None
    return [yi - pi for yi, pi in zip(y, p)]
