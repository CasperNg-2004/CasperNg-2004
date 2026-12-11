"""Generate the retro RPG menu artwork in profile-assets/.

GitHub shows README images without web fonts, so every letter is drawn
as pixel rectangles from the 5x7 font below. Run from the repository root:

    python3 tools/make_rpg_assets.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "profile-assets"

# Palette
BG = "#1b1530"      # page / window background
PANEL = "#2a2148"   # raised panel
DEEP = "#120e22"    # inset areas, bar troughs
LINE = "#e9e2ff"    # white window border
ROYAL = "#7a5cc7"   # outer purple border
GOLD = "#ffd84d"    # titles
CYAN = "#7be1df"    # accents, XP
PINK = "#ff6b8a"    # HP
CREAM = "#fff6d5"   # body text
MUTED = "#8c80b3"   # secondary text

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "10001", "11001", "10101", "10011", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
    ":": ["0", "1", "1", "0", "1", "1", "0"],
    ".": ["0", "0", "0", "0", "0", "1", "1"],
    ",": ["00", "00", "00", "00", "01", "01", "10"],
    "!": ["1", "1", "1", "1", "1", "0", "1"],
    "'": ["1", "1", "0", "0", "0", "0", "0"],
    "-": ["000", "000", "000", "111", "000", "000", "000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "+": ["000", "000", "010", "111", "010", "000", "000"],
    "#": ["01010", "01010", "11111", "01010", "11111", "01010", "01010"],
    "@": ["01110", "10001", "10111", "10101", "10111", "10000", "01111"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
    "(": ["01", "10", "10", "10", "10", "10", "01"],
    ")": ["10", "01", "01", "01", "01", "01", "10"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    # icons
    ">": ["10000", "11000", "11100", "11110", "11100", "11000", "10000"],   # menu cursor
    "*": ["00100", "00100", "11111", "01110", "01110", "11011", "10001"],   # star
    "^": ["00001", "00011", "10110", "11100", "01000", "10100", "00000"],   # sword
    "~": ["01010", "11111", "11111", "11111", "01110", "00100", "00000"],   # heart
    "=": ["11111", "10001", "11011", "10101", "10001", "11111", "00000"],   # envelope
    "$": ["00000", "00001", "00010", "10100", "01000", "00000", "00000"],   # check mark
}


def text_width(text, scale, gap=1):
    w = 0
    for ch in text:
        w += (len(FONT[ch][0]) + gap) * scale
    return w - gap * scale if text else 0


def pixel_text(text, x, y, scale, fill, gap=1, extra=""):
    """Return a <path> drawing text with its top-left corner at x, y."""
    parts = []
    cx = x
    for ch in text:
        glyph = FONT[ch]
        for row, bits in enumerate(glyph):
            col = 0
            while col < len(bits):
                if bits[col] == "1":
                    start = col
                    while col < len(bits) and bits[col] == "1":
                        col += 1
                    px, py = cx + start * scale, y + row * scale
                    parts.append(f"M{px:g} {py:g}h{(col - start) * scale:g}v{scale:g}h-{(col - start) * scale:g}z")
                else:
                    col += 1
        cx += (len(glyph[0]) + gap) * scale
    return f'<path fill="{fill}" shape-rendering="crispEdges"{extra} d="{"".join(parts)}"/>'


REDUCED = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w, h, title, body, style="", desc=""):
    style_el = f"<style>{style}{REDUCED}</style>" if style else ""
    desc_el = f"<desc>{escape(desc)}</desc>" if desc else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f"{style_el}<title>{escape(title)}</title>{desc_el}{body}</svg>\n"
    )


def window(x, y, w, h, fill=PANEL, outer=ROYAL):
    """RPG window: purple outer frame, dark gap, white inner border."""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{outer}"/>'
        f'<rect x="{x + 3}" y="{y + 3}" width="{w - 6}" height="{h - 6}" fill="{BG}"/>'
        f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" fill="{LINE}"/>'
        f'<rect x="{x + 9}" y="{y + 9}" width="{w - 18}" height="{h - 18}" fill="{fill}"/>'
    )


def bar(x, y, w, label, color, frac, cls):
    return (
        pixel_text(label, x, y + 2, 2, color)
        + f'<rect x="{x + 28}" y="{y}" width="{w}" height="18" fill="{LINE}"/>'
        + f'<rect x="{x + 31}" y="{y + 3}" width="{w - 6}" height="12" fill="{DEEP}"/>'
        + f'<rect class="{cls}" x="{x + 31}" y="{y + 3}" width="{(w - 6) * frac:g}" height="12" fill="{color}"/>'
    )


AVATAR = [  # 12 x 14 hero sprite
    "....HHHH....",
    "...HHHHHH...",
    "..HHHHHHHH..",
    "..HSSSSSSH..",
    "..SSESSESS..",
    "..SSSSSSSS..",
    "...SSMMSS...",
    "..CCCCCCCC..",
    ".CCCCYYCCCC.",
    ".SCCCYYCCCS.",
    ".SCCCCCCCCS.",
    "..PPPPPPPP..",
    "..PPP..PPP..",
    "..BBB..BBB..",
]
AVATAR_COLORS = {"H": "#3b2a1a", "S": "#f2c79b", "E": BG, "M": "#c2706a",
                 "C": CYAN, "Y": GOLD, "P": "#4a3a7a", "B": "#2a1d10"}


def sprite(x, y, scale):
    out = []
    for color_key, color in AVATAR_COLORS.items():
        d = []
        for r, row in enumerate(AVATAR):
            for c, ch in enumerate(row):
                if ch == color_key:
                    d.append(f"M{x + c * scale} {y + r * scale}h{scale}v{scale}h-{scale}z")
        out.append(f'<path fill="{color}" shape-rendering="crispEdges" d="{"".join(d)}"/>')
    return "".join(out)


BANNER_STYLE = (
    ".blink{animation:blink 1.1s steps(1) infinite}"
    "@keyframes blink{50%{opacity:0}}"
    ".bob{animation:bob 2.4s steps(2) infinite}"
    "@keyframes bob{50%{transform:translateY(-4px)}}"
    ".xp{animation:xp 3s ease-out both}"
    "@keyframes xp{from{width:0}}"
    ".twinkle{animation:twinkle 2s steps(2) infinite}"
    ".twinkle2{animation:twinkle 2s steps(2) -1s infinite}"
    "@keyframes twinkle{50%{opacity:.25}}"
)


def stars(points, cls):
    return "".join(
        f'<path class="{cls}" fill="{c}" shape-rendering="crispEdges" d="M{x} {y - 4}h2v4h4v2h-4v4h-2v-4h-4v-2h4z"/>'
        for x, y, c in points
    )


def banner():
    w, h = 1000, 330
    body = [f'<rect width="{w}" height="{h}" fill="{BG}"/>', window(0, 0, w, h)]
    # portrait window
    body.append(window(36, 36, 220, 258, fill=DEEP))
    body.append(f'<g class="bob">{sprite(74, 82, 12)}</g>')
    body.append(pixel_text("LV. FINAL YEAR", 74, 262, 2, MUTED))
    # name and details
    body.append(pixel_text("YIN HERN", 292, 52, 8, GOLD))
    body.append(pixel_text("DEVELOPER X GAMER", 294, 126, 3, CYAN))
    body.append(pixel_text("CLASS: DATA MAGE", 294, 166, 2, CREAM))
    body.append(pixel_text("GUILD: UTAR KAMPAR", 294, 190, 2, CREAM))
    body.append(pixel_text("SKILLS: PYTHON, DATA, AI", 294, 214, 2, CREAM))
    body.append(bar(294, 246, 300, "HP", PINK, 1, "xp"))
    body.append(bar(294, 272, 300, "XP", CYAN, 0.72, "xp"))
    # quest prompt
    body.append(window(680, 166, 284, 128, fill=DEEP))
    body.append(pixel_text("NOW SEEKING:", 704, 192, 2, GOLD))
    body.append(pixel_text("DATA SCIENTIST", 704, 220, 2, CREAM))
    body.append(pixel_text("DATA ANALYST", 704, 244, 2, CREAM))
    body.append(pixel_text(">", 920, 260, 2, CYAN, extra=' class="blink"'))
    body.append(pixel_text("PRESS START", 774, 60, 2, CREAM, extra=' class="blink"'))
    body.append(stars([(722, 74, CYAN), (946, 118, GOLD), (640, 44, LINE)], "twinkle"))
    body.append(stars([(900, 44, CYAN), (660, 132, GOLD)], "twinkle2"))
    return svg(w, h, "Yin Hern — Developer × Gamer",
               "".join(body), BANNER_STYLE,
               "Retro RPG character window: Yin Hern, class Data Mage, guild UTAR Kampar, "
               "skills Python, data and AI. Now seeking Data Scientist and Data Analyst roles.")


def banner_mobile():
    w, h = 480, 300
    body = [f'<rect width="{w}" height="{h}" fill="{BG}"/>', window(0, 0, w, h)]
    body.append(window(24, 24, 120, 140, fill=DEEP))
    body.append(f'<g class="bob">{sprite(48, 44, 6)}</g>')
    body.append(pixel_text("YIN HERN", 162, 32, 5, GOLD))
    body.append(pixel_text("DEVELOPER X GAMER", 164, 80, 2, CYAN))
    body.append(pixel_text("CLASS: DATA MAGE", 164, 108, 2, CREAM))
    body.append(pixel_text("GUILD: UTAR", 164, 128, 2, CREAM))
    body.append(bar(164, 150, 230, "HP", PINK, 1, "xp"))
    body.append(window(24, 184, 432, 92, fill=DEEP))
    body.append(pixel_text("NOW SEEKING:", 46, 206, 2, GOLD))
    body.append(pixel_text("DATA SCIENTIST / DATA ANALYST", 46, 232, 2, CREAM))
    body.append(pixel_text(">", 424, 250, 2, CYAN, extra=' class="blink"'))
    body.append(stars([(440, 40, CYAN), (452, 140, GOLD)], "twinkle"))
    return svg(w, h, "Yin Hern — Developer × Gamer", "".join(body), BANNER_STYLE,
               "Retro RPG character window: Yin Hern, Data Mage. Now seeking Data Scientist "
               "and Data Analyst roles.")


def heading(name, icon, label, title):
    w, h = 360, 52
    tw = text_width(f"{icon} {label}", 3)
    w = max(w, tw + 48)
    body = window(0, 0, w, h, fill=DEEP) + pixel_text(icon, 24, 16, 3, CYAN) + \
        pixel_text(label, 24 + text_width(icon + " ", 3) + 3, 16, 3, GOLD)
    (OUT / name).write_text(svg(w, h, title, body))


def button(name, icon, label, title, selected=False):
    w, h = 148, 40
    fill = ROYAL if selected else PANEL
    body = (f'<rect width="{w}" height="{h}" fill="{LINE}"/>'
            f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" fill="{fill}"/>')
    tw = text_width(f"{icon} {label}", 2)
    x = (w - tw) // 2
    body += pixel_text(icon, x, 13, 2, GOLD if selected else CYAN)
    body += pixel_text(label, x + text_width(icon + " ", 2) + 2, 13, 2, CREAM)
    (OUT / name).write_text(svg(w, h, title, body))


def quest_tag(name, label, title):
    w, h = 420, 48
    body = (f'<rect width="{w}" height="{h}" fill="{ROYAL}"/>'
            f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" fill="{PANEL}"/>'
            + pixel_text("*", 18, 17, 2, GOLD)
            + pixel_text(label, 40, 17, 2, CYAN)
            + f'<rect x="{w - 140}" y="12" width="124" height="24" fill="{DEEP}"/>'
            + pixel_text("$ CLEARED", w - 130, 17, 2, GOLD))
    (OUT / name).write_text(svg(w, h, title, body))


def divider():
    w, h = 1000, 22
    d = "".join(f"M{x} 10h8v2h-8z" for x in range(0, 470, 16))
    d += "".join(f"M{x} 10h8v2h-8z" for x in range(530, 1000, 16))
    body = (f'<path fill="{ROYAL}" shape-rendering="crispEdges" d="{d}"/>'
            + pixel_text("~", 476, 4, 2, PINK) + pixel_text("~", 494, 4, 2, PINK)
            + pixel_text("~", 512, 4, 2, PINK))
    (OUT / "divider.svg").write_text(svg(w, h, "Section divider", body))


INVENTORY = ["PYTHON", "JS", "KOTLIN", "JAVA", "C++", "FASTAPI",
             "SUPABASE", "DOCKER", "GIT", "VS CODE", "BLENDER", ""]


def inventory():
    cols, cell, gap, pad = 6, 150, 10, 24
    rows = (len(INVENTORY) + cols - 1) // cols
    w = pad * 2 + cols * cell + (cols - 1) * gap
    h = pad * 2 + rows * 64 + (rows - 1) * gap
    body = [window(0, 0, w, h, fill=PANEL)]
    for i, item in enumerate(INVENTORY):
        r, c = divmod(i, cols)
        x, y = pad + c * (cell + gap), pad + r * (64 + gap)
        border = MUTED if not item else ROYAL
        body.append(f'<rect x="{x}" y="{y}" width="{cell}" height="64" fill="{border}"/>'
                    f'<rect x="{x + 3}" y="{y + 3}" width="{cell - 6}" height="58" fill="{DEEP}"/>')
        label = item or "EMPTY"
        tw = text_width(label, 2)
        body.append(pixel_text(label, x + (cell - tw) // 2, y + 25, 2, CREAM if item else MUTED))
    (OUT / "inventory.svg").write_text(
        svg(w, h, "Inventory: Python, JavaScript, Kotlin, Java, C++, FastAPI, Supabase, Docker, Git, VS Code, Blender",
            "".join(body)))


def main():
    (OUT / "banner.svg").write_text(banner())
    (OUT / "banner-mobile.svg").write_text(banner_mobile())
    heading("player-profile.svg", "*", "PLAYER PROFILE", "Player Profile")
    heading("project-involved.svg", "*", "QUEST LOG", "Quest Log — projects")
    heading("my-toolkit.svg", "^", "INVENTORY", "Inventory — my toolkit")
    heading("current-quests.svg", ">", "CURRENT QUESTS", "Current Quests")
    heading("lets-connect.svg", "~", "JOIN MY PARTY", "Join My Party — let's connect")
    heading("off-the-clock.svg", "*", "PLAYER STATS", "Player Stats")
    button("linkedin.svg", ">", "LINKEDIN", "LinkedIn", selected=True)
    button("email.svg", "=", "EMAIL", "Email")
    button("repositories.svg", "*", "REPOS", "Repositories")
    quest_tag("data-ai.svg", "DATA & AI", "Data and AI quest — cleared")
    quest_tag("interactive-website.svg", "INTERACTIVE WEBSITE", "Interactive website quest — cleared")
    quest_tag("mobile.svg", "MOBILE DEVELOPMENT", "Mobile development quest — cleared")
    quest_tag("systems.svg", "SYSTEMS & LOGIC", "Systems and logic quest — cleared")
    divider()
    inventory()


if __name__ == "__main__":
    main()
