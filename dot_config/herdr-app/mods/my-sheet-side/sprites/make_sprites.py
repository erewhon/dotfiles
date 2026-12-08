"""Builds the agent-card pixel sprites (16x16, two frames each) as crisp SVGs.

Run from this folder: python3 make_sprites.py. Each sprite is ASCII art; frame B
replaces the listed rows of frame A. '.' is transparent.
"""

from pathlib import Path

SPRITES: dict[str, dict] = {
    "robot": {
        "colors": {"a": "#ff5f5f", "A": "#ffd75f", "b": "#9e9e9e", "h": "#5f87af", "w": "#d7e4f0",
                   "e": "#00d7ff", "m": "#5f87af", "d": "#87afd7", "l": "#5f87af", "k": "#3a3a3a"},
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
        "b": {1: ".......AA.......", 5: "...hwwwwwwwwh...", 6: "...heeeweeewh...",
              11: "..lddddddddddl..", 12: "..l..dddddd..l..", 10: "..l..dddddd..l.."},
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
        "b": {6: "..kkkkkkkkkk....", 7: "..keekkkeekk....",
              10: "...ksskksskk.t..", 11: "..kkkkkkkkkkkt..", 12: "..kkkkkkkkkkkt..", 13: "..kkkkkkkkkk.t.."},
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
        "b": {4: "....yeeyyyo.....", 5: "....yyyyyyooo...", 7: "..y.yyyyyyy..y..",
              8: "..yyyyyyyyyyyy..", 13: "..bbbbbbbbbbbb..", 14: ".bbbBbbbbBbbbBb.", 15: "..bbbbbbbbbbbb.."},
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
        "b": {4: "...gggggggggg...", 5: "...gwwggggwwg...", 6: "...geeggggeeg...",
              13: "..g.ggg.ggg.gg..", 14: "....g...g...g...", 9: "..ggggggeegggg.."},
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
        a = spec["a"]
        assert len(a) == 16, name
        b = [spec["b"].get(i, row) for i, row in enumerate(a)]
        (out / f"{name}-a.svg").write_text(svg(a, spec["colors"]))
        (out / f"{name}-b.svg").write_text(svg(b, spec["colors"]))


if __name__ == "__main__":
    main()
