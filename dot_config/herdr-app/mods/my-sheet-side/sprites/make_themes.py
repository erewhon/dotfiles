"""Vector (non-pixel) agent sprites for the card view: a fantasy and an anime theme.

Run: uv run make_themes.py   (writes <name>-{a,b,c,s1,s2}.svg next to this file)

Frames match make_sprites.py: a/b are the two moving poses, c is a blink,
s1/s2 are asleep (a slow breath apart). Every character is a small chibi on a
64x64 canvas built from the shared head/eyes/arm pieces below.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

OUT = Path(__file__).parent
INK = "#2a2233"


@dataclass(frozen=True)
class Pose:
    """One animation frame."""

    dy: float = 0.0  # whole-body offset
    arm: bool = False  # the active arm is raised
    shut: bool = False  # eyes closed
    asleep: bool = False  # head nodded forward
    fx: bool = False  # sparkles, glow and the like


POSES: dict[str, Pose] = {
    "a": Pose(),
    "b": Pose(dy=-1.5, arm=True, fx=True),
    "c": Pose(shut=True),
    "s1": Pose(dy=2.0, shut=True, asleep=True),
    "s2": Pose(dy=2.9, shut=True, asleep=True),
}


def grad(gid: str, top: str, bottom: str) -> str:
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    )


def glow(gid: str, color: str) -> str:
    return (
        f'<radialGradient id="{gid}"><stop offset="0" stop-color="#ffffff"/>'
        f'<stop offset="0.45" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
    )


def head(skin: str = "#ffdcc0", shade: str = "#f2b998") -> str:
    return (
        f'<circle cx="32" cy="27" r="14" fill="{skin}"/>'
        f'<path d="M19.5 33 Q32 45 44.5 33 Q40 41.5 32 41.5 Q24 41.5 19.5 33Z" fill="{shade}" opacity="0.55"/>'
        '<ellipse cx="22.5" cy="32" rx="3" ry="1.8" fill="#ff8f8f" opacity="0.45"/>'
        '<ellipse cx="41.5" cy="32" rx="3" ry="1.8" fill="#ff8f8f" opacity="0.45"/>'
    )


def eyes(p: Pose, iris: str | None = None, y: float = 28.0) -> str:
    """Small bead eyes, or large anime eyes when an iris color is given."""
    out = []
    for x in (25.5, 38.5):
        if p.shut:
            bend = 2.2 if p.asleep else -2.2
            out.append(
                f'<path d="M{x - 3} {y} q3 {bend} 6 0" fill="none" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>'
            )
        elif iris:
            out.append(
                f'<ellipse cx="{x}" cy="{y}" rx="3.5" ry="4.5" fill="{INK}"/>'
                f'<ellipse cx="{x}" cy="{y + 0.9}" rx="2.7" ry="3.3" fill="{iris}"/>'
                f'<ellipse cx="{x}" cy="{y + 0.4}" rx="1.3" ry="1.9" fill="{INK}"/>'
                f'<circle cx="{x - 1.2}" cy="{y - 1.8}" r="1.35" fill="#fff"/>'
                f'<circle cx="{x + 1.3}" cy="{y + 2}" r="0.7" fill="#fff" opacity="0.9"/>'
            )
        else:
            out.append(
                f'<ellipse cx="{x}" cy="{y}" rx="2.1" ry="2.9" fill="{INK}"/>'
                f'<circle cx="{x - 0.7}" cy="{y - 1}" r="0.9" fill="#fff"/>'
            )
    return "".join(out)


def mouth(p: Pose, y: float = 35.0) -> str:
    if p.asleep:
        return f'<ellipse cx="32" cy="{y + 0.3}" rx="1.1" ry="1.4" fill="#8a4a52"/>'
    if p.fx:
        return f'<path d="M29.4 {y - 0.6} Q32 {y + 3.6} 34.6 {y - 0.6}Z" fill="#a8434f"/>'
    return f'<path d="M30 {y} q2 1.8 4 0" fill="none" stroke="#8a4a52" stroke-width="1.2" stroke-linecap="round"/>'


def arm(side: int, raised: bool, sleeve: str, skin: str = "#ffdcc0") -> str:
    """side -1 is the viewer's left. Returns sleeve plus hand."""
    sx = 32 + side * 9.5
    hx, hy = (32 + side * 17, 39.5) if raised else (32 + side * 14.5, 51.0)
    return (
        f'<path d="M{sx} 43 L{hx} {hy}" stroke="{sleeve}" stroke-width="5.4" stroke-linecap="round"/>'
        f'<circle cx="{hx}" cy="{hy}" r="2.7" fill="{skin}"/>'
    )


def sparkle(x: float, y: float, r: float, color: str = "#fff6b0") -> str:
    k = r * 0.28
    return (
        f'<path d="M{x} {y - r} L{x + k} {y - k} L{x + r} {y} L{x + k} {y + k} L{x} {y + r} '
        f'L{x - k} {y + k} L{x - r} {y} L{x - k} {y - k}Z" fill="{color}"/>'
    )


def legs(color: str, shoe: str) -> str:
    return (
        f'<rect x="26" y="54" width="4.6" height="6" rx="1.6" fill="{color}"/>'
        f'<rect x="33.4" y="54" width="4.6" height="6" rx="1.6" fill="{color}"/>'
        f'<ellipse cx="27.8" cy="60.3" rx="3.6" ry="2" fill="{shoe}"/>'
        f'<ellipse cx="36.2" cy="60.3" rx="3.6" ry="2" fill="{shoe}"/>'
    )


def torso(fill: str, wide: float = 0.0) -> str:
    """A soft trapezoid from the neck to the hem; wide > 0 flares it into a robe."""
    l, r = 20 - wide, 44 + wide
    return f'<path d="M23 40 Q32 37 41 40 L{r} 56 Q32 59.5 {l} 56Z" fill="{fill}"/>'


def assemble(defs: str, back: str, body: str, face: str, front: str, p: Pose) -> str:
    """back: behind the body. body: torso and arms. face: the head group, which nods when asleep."""
    nod = ' transform="rotate(7 32 42)"' if p.asleep else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
        f"<defs>{defs}</defs>"
        '<ellipse cx="32" cy="61.5" rx="13" ry="2.2" fill="#000" opacity="0.22"/>'
        f'<g transform="translate(0 {p.dy})">{back}{body}<g{nod}>{face}</g>{front}</g></svg>'
    )


# --- fantasy ---------------------------------------------------------------


def wizard(p: Pose) -> str:
    defs = grad("robe", "#5b6fe0", "#2f3a94") + grad("hat", "#6a7df0", "#313c9c") + glow("orb", "#7df3ff")
    lift = -4 if p.arm else 0
    staff = (
        f'<path d="M49 {59 + lift} L49 {21 + lift}" stroke="#8a5a34" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M45.6 {21 + lift} q3.4 -6 6.8 0" fill="none" stroke="#8a5a34" stroke-width="2" stroke-linecap="round"/>'
        + (f'<circle cx="49" cy="{17 + lift}" r="9" fill="url(#orb)" opacity="0.75"/>' if p.fx else "")
        + f'<circle cx="49" cy="{17 + lift}" r="{4.6 if p.fx else 3.6}" fill="url(#orb)"/>'
        + f'<circle cx="49" cy="{17 + lift}" r="2.1" fill="#e9fdff"/>'
    )
    body = (
        torso("url(#robe)", wide=3)
        + '<path d="M30.4 39 L33.6 39 L34.6 58 L29.4 58Z" fill="#f4d35e" opacity="0.9"/>'
        + arm(-1, False, "#4353bd")
        + staff
        + arm(1, p.arm, "#4353bd")
    )
    beard = (
        '<path d="M19.5 30 Q19 45 32 53 Q45 45 44.5 30 Q40 36.5 32 36.5 Q24 36.5 19.5 30Z" fill="#f4f4f8"/>'
        '<path d="M24 41 Q32 50 40 41 Q36 47.5 32 49 Q28 47.5 24 41Z" fill="#d5d7e6"/>'
        '<path d="M25 33.4 Q29 31 32 33.6 Q35 31 39 33.4 Q35.5 37 32 35.2 Q28.5 37 25 33.4Z" fill="#ffffff"/>'
    )
    hat = (
        '<path d="M20.5 17.5 Q25 5 39.5 0.8 Q37 9 43.5 17.5 Q32 12.5 20.5 17.5Z" fill="url(#hat)"/>'
        '<path d="M13.5 20.5 Q32 9 50.5 20.5 Q32 16.5 13.5 20.5Z" fill="#273082"/>'
        '<path d="M13.5 20.5 Q32 13 50.5 20.5 Q32 18.6 13.5 20.5Z" fill="#4a5bd0"/>'
        + sparkle(31.5, 10.5, 2.6, "#f4d35e")
    )
    brows = (
        '<path d="M22.4 23.6 q3.2 -2 6.2 -0.4" fill="none" stroke="#f4f4f8" stroke-width="1.9" stroke-linecap="round"/>'
        '<path d="M35.4 23.2 q3 -1.6 6.2 0.4" fill="none" stroke="#f4f4f8" stroke-width="1.9" stroke-linecap="round"/>'
    )
    face = head() + eyes(p, y=27.4) + beard + brows + hat
    front = (sparkle(57, 11 + lift, 2.4) + sparkle(41.5, 9 + lift, 1.7) + sparkle(56, 25 + lift, 1.5)) if p.fx else ""
    return assemble(defs, "", body, face, front, p)


def elf(p: Pose) -> str:
    defs = grad("tunic", "#5fbf6a", "#2f7d46") + grad("hair", "#ffe9a0", "#e2b94f")
    back = (
        '<path d="M17 24 Q13 42 18.5 52 Q24 48 24 38 L40 38 Q40 48 45.5 52 Q51 42 47 24Z" fill="url(#hair)"/>'
        # A short bow slung behind the left shoulder.
        '<path d="M12 36 Q4.5 47 12 58" fill="none" stroke="#8a5a34" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M12 36 L12 58" stroke="#f3ead2" stroke-width="0.7"/>'
    )
    body = (
        legs("#6b4a2f", "#4a3220")
        + torso("url(#tunic)")
        + '<path d="M20.6 51.4 Q32 54.4 43.4 51.4 L43.8 53.4 Q32 56.6 20.2 53.4Z" fill="#6b4a2f"/>'
        + '<rect x="30.4" y="52" width="3.2" height="3.2" rx="0.8" fill="#f4d35e"/>'
        + '<path d="M27 39.2 L32 45 L37 39.2 Q32 37.4 27 39.2Z" fill="#f3ead2"/>'
        + arm(-1, False, "#3f9a55")
        + arm(1, p.arm, "#3f9a55")
    )
    ears = (
        '<path d="M19 25 L7.5 19.5 L19.6 33.5Z" fill="#ffdcc0"/><path d="M18 26.5 L11 22.6 L18.4 31Z" fill="#f2b998"/>'
        '<path d="M45 25 L56.5 19.5 L44.4 33.5Z" fill="#ffdcc0"/><path d="M46 26.5 L53 22.6 L45.6 31Z" fill="#f2b998"/>'
    )
    fringe = (
        '<path d="M17 27 Q16.5 11 32 11 Q47.5 11 47 27 Q43.5 19.5 33.5 17.5 Q30 22.5 22.5 22.5 Q19 24 17 27Z" fill="url(#hair)"/>'
        '<path d="M19 21.8 Q32 17.4 45 21.8" fill="none" stroke="#3f9a55" stroke-width="1.5"/>'
        '<path d="M32 17.4 l2 2.5 l-2 2.5 l-2 -2.5Z" fill="#7df3c0"/>'
    )
    face = ears + head() + eyes(p, iris="#3aa76d") + mouth(p) + fringe
    leaf = '<path d="M{x} {y} q3.4 -3.6 6.4 0 q-3 3.6 -6.4 0Z" fill="#8fe07f"/>'
    front = (leaf.format(x=51, y=30) + leaf.format(x=54.5, y=43) + sparkle(56.5, 36, 1.5, "#d8ffc8")) if p.fx else ""
    return assemble(defs, back, body, face, front, p)


def knight(p: Pose) -> str:
    defs = grad("steel", "#e6ebf5", "#8d97ad") + grad("tab", "#e25563", "#9c2638") + grad("blade", "#ffffff", "#b9c6dc")
    hx, hy = (49, 39.5) if p.arm else (46.5, 51)
    tip = hy - 27 if p.arm else hy - 24
    sword = (
        f'<path d="M{hx - 1.5} {hy - 4.4} L{hx} {tip} L{hx + 1.5} {hy - 4.4}Z" fill="url(#blade)"/>'
        f'<rect x="{hx - 3.8}" y="{hy - 4.8}" width="7.6" height="1.9" rx="0.9" fill="#f4d35e"/>'
        f'<rect x="{hx - 0.9}" y="{hy - 3.2}" width="1.8" height="5" rx="0.9" fill="#8a5a34"/>'
    )
    shield = (
        '<path d="M8.5 42 Q15.5 39.4 22.5 42 Q23.2 53.4 15.5 58.4 Q7.8 53.4 8.5 42Z" fill="#3f63c9"/>'
        '<path d="M10.6 43.6 Q15.5 41.8 20.4 43.6 Q20.8 52 15.5 55.8 Q10.2 52 10.6 43.6Z" fill="#5c82e8"/>'
        + sparkle(15.5, 48.4, 3.3, "#f4d35e")
    )
    body = (
        legs("#8d97ad", "#5c657a")
        + torso("url(#steel)")
        + '<path d="M26.4 39.4 L37.6 39.4 L39.6 57.6 Q32 59 24.4 57.6Z" fill="url(#tab)"/>'
        + '<path d="M30.9 43 h2.2 v3 h3 v2.2 h-3 v6 h-2.2 v-6 h-3 v-2.2 h3Z" fill="#f4d35e"/>'
        + arm(-1, False, "#aab3c7", "#cdd4e3")
        + shield
        + arm(1, p.arm, "#aab3c7", "#cdd4e3")
        + sword
    )
    helmet = (
        '<path d="M34 11 Q40 0.5 51 6.5 Q45.5 8 44.8 14.5 Q40 10.6 34 11Z" fill="#e25563"/>'
        '<path d="M16.5 30 Q15 10.5 32 10.5 Q49 10.5 47.5 30 L43.6 38.4 Q41.6 30 41.6 23.6 Q32 20.4 22.4 23.6 Q22.4 30 20.4 38.4Z" fill="url(#steel)"/>'
        '<path d="M30.9 10.6 h2.2 v13.6 h-2.2Z" fill="#c2c9d9"/>'
        '<path d="M22.4 23.6 Q32 20.4 41.6 23.6" fill="none" stroke="#6f7890" stroke-width="1.1"/>'
    )
    face = head() + eyes(p, y=29) + mouth(p, y=35.6) + helmet
    front = (sparkle(hx + 5.5, tip + 4, 2.3) + sparkle(hx - 5, tip + 9, 1.5)) if p.fx else ""
    return assemble(defs, "", body, face, front, p)


# --- anime -----------------------------------------------------------------


def sakura(p: Pose) -> str:
    defs = grad("hair", "#ffb3d1", "#f0699f") + grad("skirt", "#3b4f9f", "#26346f")
    sway = 1.6 if p.fx else 0.0
    tails = (
        f'<path d="M18.5 17 Q{3 - sway} 24 {7 - sway} 48 Q{13 - sway} 50 17 39 Q15.5 30 21 23Z" fill="url(#hair)"/>'
        f'<path d="M45.5 17 Q{61 + sway} 24 {57 + sway} 48 Q{51 + sway} 50 47 39 Q48.5 30 43 23Z" fill="url(#hair)"/>'
    )
    body = (
        legs("#ffdcc0", "#5a3a2a")
        + '<path d="M19.4 49 L44.6 49 L46.6 56.6 Q32 59.8 17.4 56.6Z" fill="url(#skirt)"/>'
        + '<path d="M23 40 Q32 37 41 40 L43 50.4 Q32 52.6 21 50.4Z" fill="#fbfbff"/>'
        + '<path d="M24 39.6 L32 47.4 L40 39.6 L37.4 38.6 L32 43.4 L26.6 38.6Z" fill="#3b4f9f"/>'
        + '<path d="M32 44.6 l-3.4 6 l3.4 -1.6 l3.4 1.6Z" fill="#e94b5f"/>'
        + arm(-1, False, "#fbfbff")
        + arm(1, p.arm, "#fbfbff")
    )
    bow = '<path d="M{x} 15.5 l-4.6 -3.4 v6.8Z M{x} 15.5 l4.6 -3.4 v6.8Z" fill="#e94b5f"/><circle cx="{x}" cy="15.5" r="1.3" fill="#ff8a98"/>'
    fringe = (
        '<path d="M16.6 28 Q15.5 10.5 32 10.5 Q48.5 10.5 47.4 28 Q45.6 22 42 19.6 Q40.6 23.4 36.4 20.4 '
        'Q34.6 24.6 30.6 20.6 Q27.6 24.4 24 20.6 Q19.4 22 16.6 28Z" fill="url(#hair)"/>'
        '<path d="M23.5 14.6 Q30 11.6 37 13.6" fill="none" stroke="#ffd9e8" stroke-width="1.5" stroke-linecap="round" opacity="0.9"/>'
        + bow.format(x=19.5)
        + bow.format(x=44.5)
    )
    face = head("#ffe6d2", "#f7c3a8") + eyes(p, iris="#3fbf8f", y=28.6) + mouth(p, y=35.4) + fringe
    heart = '<path d="M{x} {y} q-2.6 -3.4 -4.6 -1.2 q-1.6 2.4 4.6 6.2 q6.2 -3.8 4.6 -6.2 q-2 -2.2 -4.6 1.2Z" fill="#ff6f91"/>'
    front = (heart.format(x=55, y=31) + sparkle(58, 43, 1.7, "#ffd9e8") + sparkle(8, 12, 1.6, "#ffd9e8")) if p.fx else ""
    return assemble(defs, tails, body, face, front, p)


def kaito(p: Pose) -> str:
    defs = grad("hair", "#4a7bd8", "#253f8a") + grad("jacket", "#ff9d4d", "#d9622b")
    body = (
        legs("#2d3348", "#f2f2f6")
        + torso("url(#jacket)")
        + '<path d="M29.4 39 L34.6 39 L35.4 58 Q32 58.8 28.6 58Z" fill="#2d3348"/>'
        + '<path d="M24.4 39.6 Q32 44.6 39.6 39.6 Q32 41.4 24.4 39.6Z" fill="#ffd9b0"/>'
        + arm(-1, False, "#e9793a")
        + arm(1, p.arm, "#e9793a")
    )
    spikes = (
        '<path d="M16.4 28 L14 19 L19 20.4 L17.6 11.5 L24 15 L26 6.5 L31.5 12.6 L37 5.5 L39 13.4 L46.5 9.5 '
        'L45 17.6 L50.5 18 L47.6 28 Q45.6 22.4 41.4 20 L38.6 24.6 L34.4 19.6 L30.4 24.6 L26.4 20 L22 23.4 Q18.6 24 16.4 28Z" fill="url(#hair)"/>'
        '<path d="M26 12.5 L29.4 16 M36.4 11.4 L37.6 15.4" stroke="#8fb4ff" stroke-width="1.2" stroke-linecap="round" opacity="0.8"/>'
    )
    phones = (
        '<path d="M16.4 27 Q16.4 8.6 32 8.6 Q47.6 8.6 47.6 27" fill="none" stroke="#2d3348" stroke-width="2.4"/>'
        '<rect x="12.6" y="23.6" width="6.4" height="10.4" rx="3" fill="#2d3348"/><rect x="45" y="23.6" width="6.4" height="10.4" rx="3" fill="#2d3348"/>'
        '<rect x="13.8" y="25.6" width="2.2" height="6.4" rx="1.1" fill="#57e0c5"/><rect x="48" y="25.6" width="2.2" height="6.4" rx="1.1" fill="#57e0c5"/>'
    )
    face = head("#ffdcc0", "#f2b998") + eyes(p, iris="#4aa3ff", y=28.6) + mouth(p, y=35.4) + spikes + phones
    note = (
        '<g fill="#57e0c5"><ellipse cx="{x}" cy="{y}" rx="2.2" ry="1.6"/>'
        '<path d="M{x1} {y} v-8 l4.4 1.4 v2 l-3.2 -1 v5.6Z"/></g>'
    )
    front = (note.format(x=54, y=22, x1=55.1) + note.format(x=8, y=14, x1=9.1)) if p.fx else ""
    return assemble(defs, "", body, face, front, p)


def neko(p: Pose) -> str:
    defs = grad("hair", "#b79bff", "#6b4bd0") + grad("dress", "#3a3550", "#211e30")
    tail = (
        '<path d="M40 54 Q56 56 55 43 Q54.4 37.6 50 39" fill="none" stroke="#6b4bd0" stroke-width="3.6" stroke-linecap="round"/>'
        if p.fx
        else '<path d="M40 54 Q54 59 57 48 Q58.4 42.4 54 42" fill="none" stroke="#6b4bd0" stroke-width="3.6" stroke-linecap="round"/>'
    )
    back = tail + '<path d="M16.5 24 Q13.5 40 19 45 L45 45 Q50.5 40 47.5 24Z" fill="url(#hair)"/>'
    body = (
        legs("#ffdcc0", "#211e30")
        + torso("url(#dress)", wide=1.5)
        + '<path d="M18.9 55 Q32 58.6 45.1 55 L45.5 56.8 Q32 60.4 18.5 56.8Z" fill="#f4f1ff"/>'
        + '<path d="M25 39.4 Q32 43.4 39 39.4 L38.4 41.6 Q32 45.4 25.6 41.6Z" fill="#f4f1ff"/>'
        + '<circle cx="32" cy="44.6" r="2" fill="#f4d35e"/><path d="M32 44.4 v2.2" stroke="#8a6a1c" stroke-width="0.8"/>'
        + arm(-1, False, "#3a3550")
        + arm(1, p.arm, "#3a3550")
    )
    ears = (
        '<path d="M18 17.5 L16.5 3.5 L29 11.5Z" fill="url(#hair)"/><path d="M19.6 14.6 L18.8 7.4 L25.2 11.6Z" fill="#ffb3d1"/>'
        '<path d="M46 17.5 L47.5 3.5 L35 11.5Z" fill="url(#hair)"/><path d="M44.4 14.6 L45.2 7.4 L38.8 11.6Z" fill="#ffb3d1"/>'
    )
    fringe = (
        '<path d="M16.6 29 Q15.5 10.5 32 10.5 Q48.5 10.5 47.4 29 Q46 23 43 20.6 Q39.6 24 35 21 Q33 24.4 29.6 21 '
        'Q25 24 21 20.6 Q18 23 16.6 29Z" fill="url(#hair)"/>'
        '<path d="M24 14.8 Q30.5 11.8 37.5 13.8" fill="none" stroke="#e2d6ff" stroke-width="1.5" stroke-linecap="round" opacity="0.9"/>'
    )
    whisker = "" if p.asleep else '<path d="M30.9 33.4 L32 34.4 L33.1 33.4Z" fill="#c9737d"/>'
    cat_mouth = (
        mouth(p, y=35.6)
        if p.asleep or p.fx
        else '<path d="M29.4 35 q1.3 1.6 2.6 0 q1.3 1.6 2.6 0" fill="none" stroke="#8a4a52" stroke-width="1.1" stroke-linecap="round"/>'
    )
    face = ears + head("#ffe6d2", "#f7c3a8") + eyes(p, iris="#f2b53a", y=28.2) + whisker + cat_mouth + fringe
    front = (sparkle(55.5, 27, 2.2, "#e2d6ff") + sparkle(8.5, 30, 1.6, "#e2d6ff")) if p.fx else ""
    return assemble(defs, back, body, face, front, p)


CHARACTERS: dict[str, Callable[[Pose], str]] = {
    "wizard": wizard,
    "elf": elf,
    "knight": knight,
    "sakura": sakura,
    "kaito": kaito,
    "neko": neko,
}


def main() -> None:
    for name, draw in CHARACTERS.items():
        for frame, pose in POSES.items():
            (OUT / f"{name}-{frame}.svg").write_text(draw(pose) + "\n")
    print(f"wrote {len(CHARACTERS) * len(POSES)} sprites to {OUT}")


if __name__ == "__main__":
    main()
