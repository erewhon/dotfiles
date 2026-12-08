"""Builds the agent-card pixel sprites (16x16) as crisp SVGs.

Run from this folder: python3 make_sprites.py. Each sprite is ASCII art; the other
frames replace the listed rows of frame "a". '.' is transparent. Frames: a/b swap while
working or blocked, c is the blink for done, s1/s2 are asleep (s2 optional: no s2 = still).
Keep STILL_IDLE in ../agents.js in step with which sprites have no s2.
"""

from pathlib import Path

SPRITES: dict[str, dict] = {
    "robot": {
        "colors": {"a": "#ff5f5f", "A": "#ffd75f", "x": "#6c7086", "X": "#8a8fa8", "b": "#9e9e9e", "h": "#5f87af",
                   "w": "#d7e4f0", "e": "#00d7ff", "m": "#5f87af", "d": "#87afd7", "l": "#5f87af", "k": "#3a3a3a"},
        "a": [
            "................",
            ".......aa.......",
            ".......bb.......",
            "....hhhhhhhh....",
            "...hwwwwwwwwh...",
            "...hweewweewh...",
            "...hweewweewh...",
            "...hwwwwwwwwh...",
            "...hwwmmmmwwh...",
            "....hhhhhhhh....",
            ".....dddddd.....",
            "...lddddddddl...",
            "...l.dddddd.l...",
            ".....dd..dd.....",
            ".....dd..dd.....",
            "....kkk..kkk....",
        ],
        # Working: arms swing, antenna flashes; eyes stay open.
        "b": {1: ".......AA.......", 10: "..l..dddddd..l..", 11: "..lddddddddddl..", 12: ".....dddddd....."},
        # Blink: eyes to slits, nothing else moves.
        "c": {5: "...hwwwwwwwwh...", 6: "...heeeweeewh..."},
        # Asleep: slits, antenna off; s2 only glows the antenna a little.
        "s1": {1: ".......xx.......", 5: "...hwwwwwwwwh...", 6: "...heeeweeewh..."},
        "s2": {1: ".......XX.......", 5: "...hwwwwwwwwh...", 6: "...heeeweeewh..."},
    },
    "cat": {
        "colors": {"k": "#e09a4f", "p": "#ffafaf", "w": "#ffffff", "e": "#303030", "n": "#ff8787",
                   "s": "#b8743a", "t": "#e09a4f"},
        "a": [
            "................",
            "..k........k....",
            "..kk......kk....",
            "..kpk....kpk....",
            "..kkkkkkkkkk....",
            "..kkkkkkkkkk....",
            "..kweekkweek....",
            "..kkkkkkkkkk....",
            "..kkkkknkkkk....",
            "...kkkkkkkk.....",
            "...ksskksskk..t.",
            "..kkkkkkkkkkk.t.",
            "..kkkkkkkkkkkt..",
            "..kkkkkkkkkkt...",
            "..kk.kk.kk.kk...",
            "................",
        ],
        # Working: tail swishes.
        "b": {10: "...ksskksskk.t..", 11: "..kkkkkkkkkkkt..", 12: "..kkkkkkkkkkkt..", 13: "..kkkkkkkkkk.t.."},
        "c": {6: "..kkkkkkkkkk....", 7: "..keekkkeekk...."},
        # Asleep: eyes shut, tail curled along the body. Still.
        "s1": {6: "..kkkkkkkkkk....", 7: "..keekkkeekk....", 10: "...ksskksskk....", 11: "..kkkkkkkkkkk...",
               12: "..kkkkkkkkkkkt..", 13: "..kkkkkkkkkttt.."},
    },
    "duck": {
        "colors": {"y": "#ffd700", "o": "#ff8700", "e": "#202020", "w": "#ffffff", "g": "#d7af00",
                   "b": "#5fafff", "B": "#87d7ff"},
        "a": [
            "................",
            ".....yyyy.......",
            "....yyyyyy......",
            "....yweyyy......",
            "....yeeyyyoo....",
            "....yyyyyyooo...",
            ".....yyyyy......",
            "..y.yyyyyyy.....",
            "..yyyyyyyyyy....",
            "..yyyggggyyyy...",
            "..yyyygggyyyy...",
            "...yyyyyyyyy....",
            "....yyyyyyy.....",
            "..bbbbbbbbbbbb..",
            ".bBbbbBbbbbBbbb.",
            "..bbbbbbbbbbbb..",
        ],
        # Working: quacks, flaps, makes waves.
        "b": {4: "....yeeyyyo.....", 5: "....yyyyyyooo...", 7: "..y.yyyyyyy..y..",
              8: "..yyyyyyyyyyyy..", 14: ".bbbBbbbbBbbbBb."},
        "c": {3: "....yyyyyy......", 4: "....yeeyyyoo...."},
        # Asleep: eye shut; only the water drifts.
        "s1": {3: "....yyyyyy......", 4: "....yeeyyyoo...."},
        "s2": {3: "....yyyyyy......", 4: "....yeeyyyoo....", 14: ".bbBbbbBbbbbBbb."},
    },
    "ghost": {
        "colors": {"g": "#c6a0f6", "G": "#a37be0", "w": "#ffffff", "e": "#24273a", "p": "#f5a0c0"},
        "a": [
            "................",
            ".....gggggg.....",
            "....gggggggg....",
            "...gggggggggg...",
            "...gwwggggwwg...",
            "...gweggggweg...",
            "...gweggggweg...",
            "..gggggggggggg..",
            "..ggpggggggpgg..",
            "..gggggeeggggg..",
            "..gggggggggggg..",
            "..gggggggggggg..",
            "..gGgggggggGgg..",
            "..gg.ggg.ggg.g..",
            "..g...g...g.....",
            "................",
        ],
        # Working: hem ripples, mouth moves.
        "b": {9: "..ggggggeegggg..", 13: "..g.ggg.ggg.gg..", 14: "....g...g...g..."},
        "c": {4: "...gggggggggg...", 5: "...gggggggggg...", 6: "...geeggggeeg..."},
        # Asleep: eyes shut. Still.
        "s1": {4: "...gggggggggg...", 5: "...gggggggggg...", 6: "...geeggggeeg..."},
    },
}


def svg(rows: list[str], colors: dict[str, str]) -> str:
    rects = []
    for y, row in enumerate(rows):
        assert len(row) == 16, (y, row, len(row))
        for x, ch in enumerate(row):
            if ch != ".":
                rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{colors[ch]}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" width="16" height="16" '
            'shape-rendering="crispEdges">' + "".join(rects) + "</svg>\n")


def main() -> None:
    out = Path(__file__).parent
    for name, spec in SPRITES.items():
        base = spec["a"]
        assert len(base) == 16, name
        (out / f"{name}-a.svg").write_text(svg(base, spec["colors"]))
        for frame in ("b", "c", "s1", "s2"):
            if frame in spec:
                rows = [spec[frame].get(i, row) for i, row in enumerate(base)]
                (out / f"{name}-{frame}.svg").write_text(svg(rows, spec["colors"]))


if __name__ == "__main__":
    main()
