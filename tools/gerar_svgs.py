"""Gera os SVGs em pixel art do README do perfil (estetica retro games).

Uso:  python tools/gerar_svgs.py
Saida: assets/*.svg

Tudo e desenhado com uma fonte bitmap 5x7 propria (sem fontes externas),
para os SVGs renderizarem iguais em qualquer navegador dentro do GitHub.
Edite a secao CONFIG para mudar textos, skills e niveis.
"""
from __future__ import annotations

import random
from pathlib import Path

# ----------------------------------------------------------------- CONFIG
USUARIO = "NatanRodrigo"
NOME = "NATAN RODRIGO"
SUBTITULO = "PROJETISTA PLENO > PROJETOS DE AUTOMAÇÃO"
HUD_ESQ = "1UP 002026"
HUD_MEIO = "HI-SCORE 999999"
HUD_DIR = "CRÉDITOS 99"

FICHA = [  # (rotulo, valor) do card PLAYER 1
    ("CLASSE", "PROJETISTA PLENO"),
    ("GUILDA", "AMBEV"),
    ("BASE", "SETE LAGOAS - MG"),
    ("ESPEC.", "AUTOMAÇÃO + SOFTWARE"),
    ("TREINO", "CIÊNCIA DA COMPUTAÇÃO"),
]
SKILLS = [  # (nome, nivel 0-10)
    ("AUTOMAÇÃO", 9),
    ("PROJETOS", 9),
    ("PYTHON", 7),
    ("JAVA / C#", 7),
    ("REACT / JS", 7),
]
SECOES = {  # arquivo -> titulo do cabecalho de secao
    "sec-quest": "QUEST LOG",
    "sec-inventario": "INVENTÁRIO",
    "sec-fases": "FASES CONCLUÍDAS",
    "sec-scores": "HIGH SCORES",
    "sec-boss": "BOSS FIGHT DIÁRIA",
}

# Paleta "Sweetie 16" (GrafxKid, uso livre)
C = {
    "noite": "#1a1c2c", "roxo": "#5d275d", "vermelho": "#b13e53",
    "laranja": "#ef7d57", "amarelo": "#ffcd75", "verde_claro": "#a7f070",
    "verde": "#38b764", "teal": "#257179", "azul_esc": "#29366f",
    "azul": "#3b5dc9", "azul_claro": "#41a6f6", "ciano": "#73eff7",
    "branco": "#f4f4f4", "cinza_claro": "#94b0c2", "cinza": "#566c86",
    "cinza_esc": "#333c57",
}

OUT = Path(__file__).resolve().parent.parent / "assets"

# ------------------------------------------------------------ FONTE 5x7
_G = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "###..|#..#.|#...#|#...#|#...#|#..#.|###..",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.",
    "J": "..###|...#.|...#.|...#.|#..#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "#####|...#.|..#..|...#.|....#|#...#|.###.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": "..##.|.#...|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|...#.|.##..",
    " ": ".....|.....|.....|.....|.....|.....|.....",
    ".": ".....|.....|.....|.....|.....|.##..|.##..",
    ",": ".....|.....|.....|.....|.##..|..#..|.#...",
    ":": ".....|.##..|.##..|.....|.##..|.##..|.....",
    "-": ".....|.....|.....|#####|.....|.....|.....",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    "/": "....#|....#|...#.|..#..|.#...|#....|#....",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "=": ".....|.....|#####|.....|#####|.....|.....",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.",
    ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    ">": ".#...|.##..|.###.|.####|.###.|.##..|.#...",
    "<": "...#.|..##.|.###.|####.|.###.|..##.|...#.",
    "*": ".....|.#.#.|#####|#####|.###.|..#..|.....",  # coracao
    "%": "##..#|##..#|...#.|..#..|.#...|#..##|#..##",
    "@": ".###.|#...#|#.###|#.#.#|#.###|#....|.###.",
    "#": ".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#.",
    "█": "#####|#####|#####|#####|#####|#####|#####",  # bloco cheio
}
# acentos: (base, linhas acima [-3,-2], linhas abaixo [7,8])
_ACUTE = ["...#.", "..#.."]
_GRAVE = [".#...", "..#.."]
_CIRC = ["..#..", ".#.#."]
_TILDE = [".##.#", "#.##."]
_ACC = {
    "Á": ("A", _ACUTE, None), "À": ("A", _GRAVE, None), "Â": ("A", _CIRC, None),
    "Ã": ("A", _TILDE, None), "É": ("E", _ACUTE, None), "Ê": ("E", _CIRC, None),
    "Í": ("I", _ACUTE, None), "Ó": ("O", _ACUTE, None), "Ô": ("O", _CIRC, None),
    "Õ": ("O", _TILDE, None), "Ú": ("U", _ACUTE, None),
    "Ç": ("C", None, ["..#..", ".##.."]),
}


def _cells(ch: str) -> list[tuple[int, int]]:
    """Coordenadas (col, lin) acesas de um caractere."""
    top = bottom = None
    if ch in _ACC:
        ch, top, bottom = _ACC[ch]
    rows = _G.get(ch, _G["?"]).split("|")
    out = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"]
    if top:
        out += [(x, y - 3) for y, r in enumerate(top) for x, c in enumerate(r) if c == "#"]
    if bottom:
        out += [(x, y + 7) for y, r in enumerate(bottom) for x, c in enumerate(r) if c == "#"]
    return out


def text_width(s: str, scale: float) -> float:
    return (len(s) * 6 - 1) * scale


def text_path(s: str, x: float, y: float, scale: float) -> str:
    """Retorna o atributo d de um path com o texto em pixels (y = topo da letra)."""
    s = s.upper()
    runs = []
    for i, ch in enumerate(s):
        cells = sorted(_cells(ch), key=lambda c: (c[1], c[0]))
        # junta pixels vizinhos na horizontal em um retangulo so
        row_map: dict[int, list[int]] = {}
        for cx, cy in cells:
            row_map.setdefault(cy, []).append(cx)
        for cy, xs in row_map.items():
            xs.sort()
            start = prev = xs[0]
            for cx in xs[1:] + [None]:
                if cx is not None and cx == prev + 1:
                    prev = cx
                    continue
                px = x + (i * 6 + start) * scale
                py = y + cy * scale
                w = (prev - start + 1) * scale
                runs.append(f"M{px:g} {py:g}h{w:g}v{scale:g}h{-w:g}z")
                if cx is not None:
                    start = prev = cx
    return "".join(runs)


def text(s, x, y, scale, fill, shadow=None, depth=1, anchor="start", extra=""):
    if anchor == "middle":
        x = x - text_width(s, scale) / 2
    elif anchor == "end":
        x = x - text_width(s, scale)
    d = text_path(s, x, y, scale)
    out = []
    if shadow:
        shadows = shadow if isinstance(shadow, list) else [shadow]
        for k, sc in reversed(list(enumerate(shadows, start=1))):
            off = k * depth * scale
            out.append(f'<path d="{d}" fill="{sc}" transform="translate({off:g} {off:g})"/>')
    out.append(f'<path d="{d}" fill="{fill}" {extra}/>')
    return "".join(out)


# ------------------------------------------------------------- HELPERS
def svg(w, h, body, style="", title="", label=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges" role="img" aria-label="{label or title}">'
        f"<title>{title}</title><style>{style}</style>{body}</svg>\n"
    )


def pixel_box(x, y, w, h, border, fill, b=4):
    """Janela estilo RPG com cantos 'serrilhados'."""
    return (
        f'<rect x="{x + b}" y="{y}" width="{w - 2 * b}" height="{h}" fill="{border}"/>'
        f'<rect x="{x}" y="{y + b}" width="{w}" height="{h - 2 * b}" fill="{border}"/>'
        f'<rect x="{x + 2 * b}" y="{y + b}" width="{w - 4 * b}" height="{h - 2 * b}" fill="{fill}"/>'
        f'<rect x="{x + b}" y="{y + 2 * b}" width="{w - 2 * b}" height="{h - 4 * b}" fill="{fill}"/>'
    )


def scanlines(w, h, opacity=0.18):
    return (
        '<defs><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="2" fill="#000" opacity="{opacity}"/></pattern></defs>'
        f'<rect width="{w}" height="{h}" fill="url(#scan)" pointer-events="none"/>'
    )


def sprite(grid: list[str], palette: dict[str, str], x, y, s):
    out = []
    for gy, row in enumerate(grid):
        gx = 0
        while gx < len(row):
            ch = row[gx]
            if ch == ".":
                gx += 1
                continue
            run = 1
            while gx + run < len(row) and row[gx + run] == ch:
                run += 1
            out.append(f'<rect x="{x + gx * s}" y="{y + gy * s}" width="{run * s}" height="{s}" fill="{palette[ch]}"/>')
            gx += run
    return "".join(out)


BLINK = "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"

# ------------------------------------------------------------- HEADER
def header():
    W, H = 1000, 340
    rnd = random.Random(7)
    b = []
    # ceu em faixas (degrade "dithered")
    bands = [C["noite"], C["noite"], C["azul_esc"], C["azul_esc"], C["roxo"], C["vermelho"]]
    bh = 270 / len(bands)
    for i, col in enumerate(bands):
        b.append(f'<rect y="{i * bh:g}" width="{W}" height="{bh + 1:g}" fill="{col}"/>')
        if i:  # dithering na transicao
            for xx in range(0, W, 8):
                b.append(f'<rect x="{xx + (4 if (xx // 8) % 2 else 0)}" y="{i * bh - 4:g}" width="4" height="4" fill="{col}"/>')
    # estrelas piscando
    for k in range(70):
        sx, sy = rnd.randrange(0, W, 4), rnd.randrange(30, 170, 4)
        sz = rnd.choice([2, 4, 4])
        col = rnd.choice([C["branco"], C["ciano"], C["amarelo"]])
        dl = rnd.uniform(0, 3)
        b.append(f'<rect class="star" style="animation-delay:{dl:.2f}s" x="{sx}" y="{sy}" width="{sz}" height="{sz}" fill="{col}"/>')
    # skyline industrial (silhuetas) nas laterais
    sil = C["cinza_esc"]
    blocks = [  # x, largura, altura
        (0, 60, 70), (60, 40, 50), (100, 70, 90), (170, 30, 60), (200, 50, 40),
        (750, 50, 50), (800, 30, 80), (830, 70, 60), (900, 40, 95), (940, 60, 55),
    ]
    for x, w, h in blocks:
        b.append(f'<rect x="{x}" y="{290 - h}" width="{w}" height="{h}" fill="{sil}"/>')
        for wy in range(290 - h + 10, 284, 14):  # janelinhas acesas
            for wx in range(x + 8, x + w - 8, 14):
                if rnd.random() < 0.45:
                    b.append(f'<rect x="{wx}" y="{wy}" width="6" height="6" fill="{C["amarelo"]}" opacity="0.85"/>')
    # chamines + fumaca
    for cx, top in [(120, 170), (912, 165)]:
        b.append(f'<rect x="{cx}" y="{top}" width="16" height="{290 - top}" fill="{sil}"/>')
        b.append(f'<rect x="{cx - 4}" y="{top}" width="24" height="8" fill="{C["cinza"]}"/>')
        for k in range(4):
            b.append(
                f'<rect class="smoke" style="animation-delay:{k * 0.9:.1f}s" x="{cx + 2}" y="{top - 14}" '
                f'width="12" height="12" fill="{C["cinza_claro"]}"/>'
            )
    # chao + esteira
    b.append(f'<rect y="290" width="{W}" height="50" fill="{C["cinza_esc"]}"/>')
    b.append(f'<rect y="290" width="{W}" height="4" fill="{C["cinza"]}"/>')
    b.append(f'<rect y="318" width="{W}" height="22" fill="{C["noite"]}"/>')
    b.append(
        f'<line class="belt" x1="0" y1="306" x2="{W}" y2="306" stroke="{C["cinza"]}" '
        'stroke-width="12" stroke-dasharray="12 12"/>'
    )
    for rx in range(10, W, 40):
        b.append(f'<rect x="{rx}" y="300" width="12" height="12" fill="{C["cinza_claro"]}"/>')
    # caixas andando na esteira
    caixa = ["LLLLLLL", "LYYYYYL", "LLLYLLL", "LLLYLLL", "LLLLLLL", "DDDDDDD"]
    pal_cx = {"L": C["laranja"], "Y": C["amarelo"], "D": C["vermelho"]}
    for k in range(4):
        b.append(
            f'<g class="box" style="animation-delay:{-k * 3.2:.1f}s">'
            f'{sprite(caixa, pal_cx, 0, 276, 4)}</g>'
        )
    # prensa / atuador pneumatico (automacao!)
    px = 470
    b.append(f'<rect x="{px - 30}" y="226" width="120" height="10" fill="{C["cinza"]}"/>')
    b.append(f'<rect x="{px - 30}" y="226" width="10" height="64" fill="{C["cinza"]}"/>')
    b.append(f'<rect x="{px + 80}" y="226" width="10" height="64" fill="{C["cinza"]}"/>')
    b.append(
        f'<g class="press"><rect x="{px + 22}" y="236" width="16" height="14" fill="{C["cinza_claro"]}"/>'
        f'<rect x="{px + 10}" y="250" width="40" height="8" fill="{C["ciano"]}"/></g>'
    )
    b.append(f'<rect class="led" x="{px + 26}" y="228" width="8" height="6" fill="{C["verde_claro"]}"/>')
    # HUD
    b.append(text(HUD_ESQ, 28, 18, 2, C["vermelho"], shadow=C["noite"]))
    b.append(text(HUD_MEIO, W / 2, 18, 2, C["branco"], shadow=C["noite"], anchor="middle"))
    b.append(text(HUD_DIR, W - 28, 18, 2, C["amarelo"], shadow=C["noite"], anchor="end"))
    # titulo
    b.append(text(NOME, W / 2, 66, 7, C["amarelo"], shadow=[C["laranja"], C["vermelho"]], anchor="middle"))
    b.append(text(SUBTITULO, W / 2, 148, 3, C["ciano"], shadow=C["noite"], anchor="middle"))
    b.append(
        f'<g class="blink">{text("> PRESS START <", W / 2, 192, 3, C["branco"], shadow=C["noite"], anchor="middle")}</g>'
    )
    b.append(scanlines(W, H))
    # moldura CRT
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="none" stroke="{C["noite"]}" stroke-width="6"/>')

    style = (
        BLINK
        + "@keyframes tw{0%,100%{opacity:1}50%{opacity:.15}}"
        + ".star{animation:tw 2.4s steps(2) infinite}"
        + ".blink{animation:blink 1.1s steps(1) infinite}"
        + "@keyframes smoke{0%{transform:translate(0,0);opacity:.9}100%{transform:translate(10px,-70px);opacity:0}}"
        + ".smoke{animation:smoke 3.6s steps(9) infinite}"
        + "@keyframes belt{to{stroke-dashoffset:-24}}"
        + ".belt{animation:belt .6s linear infinite}"
        + f"@keyframes box{{from{{transform:translateX(-40px)}}to{{transform:translateX({W + 40}px)}}}}"
        + ".box{animation:box 12.8s linear infinite}"
        + "@keyframes press{0%,40%,100%{transform:translateY(0)}50%,70%{transform:translateY(14px)}}"
        + ".press{animation:press 3.2s steps(4) infinite}"
        + "@keyframes led{0%,45%{fill:#a7f070}50%,75%{fill:#b13e53}80%,100%{fill:#a7f070}}"
        + ".led{animation:led 3.2s steps(1) infinite}"
    )
    clip = f'<defs><clipPath id="crt"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>'
    body = clip + f'<g clip-path="url(#crt)">{"".join(b)}</g>'
    return svg(W, H, body, style, title=f"{NOME} - {SUBTITULO}")


# ------------------------------------------------------------- PLAYER CARD
AVATAR = [  # 16x20, personagem original: projetista com capacete de obra
    "......YYYY......",
    "....YYYWWYYY....",
    "...YYYYWWYYYY...",
    "...YYYYYYYYYY...",
    "..OOOOOOOOOOOO..",
    "...HHHHHHHHHH...",
    "...HSSSSSSSSH...",
    "...SSKSSSSKSS...",
    "...SSKSSSSKSS...",
    "...SSSSSSSSSS...",
    "....SSSMMSSS....",
    ".....SSSSSS.....",
    "...BBBBWWBBBB...",
    "..BBBBBWWBBBBB..",
    "..BBGBBBBBBGBB..",
    "..SBBBBBBBBBBS..",
    "..SBBBBBBBBBBS..",
    "...PPPPPPPPPP...",
    "...PPPP..PPPP...",
    "..KKKKK..KKKKK..",
]
AVATAR_PAL = {
    "Y": C["amarelo"], "O": C["laranja"], "H": C["cinza_esc"], "S": "#f2b28c",
    "K": C["noite"], "M": C["vermelho"], "B": C["azul"], "W": C["branco"],
    "G": C["verde_claro"], "P": C["azul_esc"],
}


def player():
    W, H = 1000, 300
    b = [pixel_box(0, 0, W, H, C["branco"], C["noite"], 4)]
    b.append(f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" fill="none" stroke="{C["azul"]}" stroke-width="4"/>')
    # avatar
    b.append(pixel_box(36, 52, 176, 210, C["azul"], C["azul_esc"], 4))
    b.append(f'<g class="bob">{sprite(AVATAR, AVATAR_PAL, 60, 72, 8)}</g>')
    b.append(text("P1", 124, 34, 3, C["vermelho"], shadow=C["roxo"], anchor="middle"))
    # ficha
    b.append(text("PLAYER 1 - STATUS", 244, 34, 3, C["amarelo"], shadow=C["laranja"]))
    y = 90
    for rot, val in FICHA:
        b.append(text(rot, 244, y, 2, C["ciano"]))
        b.append(text(":", 244 + 7 * 12, y, 2, C["cinza"]))
        b.append(text(val, 244 + 9 * 12, y, 2, C["branco"]))
        y += 34
    # skills / barras de XP
    b.append(text("SKILLS", 640, 70, 2, C["amarelo"]))
    y = 100
    seg, gap, n = 14, 4, 10
    for i, (nome, nivel) in enumerate(SKILLS):
        b.append(text(nome, 640, y, 2, C["branco"]))
        bx = 790
        b.append(f'<rect x="{bx - 4}" y="{y - 4}" width="{n * (seg + gap) + 4}" height="22" fill="{C["cinza_esc"]}"/>')
        for k in range(n):
            col = C["verde_claro"] if k < nivel else C["cinza"]
            cls = 'class="xp" ' if k < nivel else ""
            delay = f'style="animation-delay:{0.3 + i * 0.25 + k * 0.06:.2f}s" ' if k < nivel else ""
            b.append(f'<rect {cls}{delay}x="{bx + k * (seg + gap)}" y="{y}" width="{seg}" height="14" fill="{col}"/>')
        y += 34
    b.append(f'<g class="blink">{text("LV.MAX EM BREVE...", 640, 268, 2, C["laranja"])}</g>')
    b.append(scanlines(W, H, 0.12))
    style = (
        BLINK
        + "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
        + ".bob{animation:bob 1s steps(2) infinite}"
        + "@keyframes xp{from{opacity:0}to{opacity:1}}"
        + ".xp{animation:xp .05s steps(1) backwards}"
        + ".blink{animation:blink 1.2s steps(1) infinite}"
    )
    return svg(W, H, "".join(b), style, title="Player 1 - Natan Rodrigo, Projetista Pleno")


# ------------------------------------------------------------- SECOES
def secao(titulo):
    W, H = 1000, 64
    b = [pixel_box(0, 4, W, 56, C["azul"], C["noite"], 4)]
    b.append(f'<g class="blink">{text(">", 28, 22, 3, C["vermelho"])}</g>')
    b.append(text(titulo, 64, 22, 3, C["amarelo"], shadow=C["laranja"]))
    # "moedinhas" decorativas a direita
    for k in range(5):
        b.append(
            f'<rect class="coin" style="animation-delay:{k * 0.15:.2f}s" x="{W - 40 - k * 28}" y="22" '
            f'width="14" height="20" fill="{C["amarelo"]}"/>'
        )
    style = (
        BLINK + ".blink{animation:blink 1s steps(1) infinite}"
        + "@keyframes coin{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.2)}}"
        + ".coin{transform-box:fill-box;transform-origin:center;animation:coin 1.2s steps(3) infinite}"
    )
    return svg(W, H, "".join(b), style, title=titulo)


# ------------------------------------------------------------- FOOTER
def footer():
    W, H = 1000, 220
    b = [f'<rect width="{W}" height="{H}" rx="18" fill="{C["noite"]}"/>']
    b.append(text("GAME OVER?", W / 2, 30, 6, C["vermelho"], shadow=C["roxo"], anchor="middle"))
    b.append(text("CONTINUE?", W / 2 - 40, 108, 4, C["branco"], shadow=C["cinza_esc"], anchor="middle"))
    for i, n in enumerate(range(9, -1, -1)):
        b.append(
            f'<g class="cd" style="animation-delay:{i}s">'
            f'{text(str(n), W / 2 + 120, 104, 5, C["amarelo"], shadow=C["laranja"], anchor="middle")}</g>'
        )
    b.append(
        f'<g class="blink">{text("INSERT COIN - VAMOS CONECTAR!", W / 2, 170, 3, C["ciano"], anchor="middle")}</g>'
    )
    b.append(scanlines(W, H, 0.15))
    style = (
        BLINK + ".blink{animation:blink 1s steps(1) infinite}"
        + "@keyframes cd{0%,9.99%{opacity:1}10%,100%{opacity:0}}"
        + ".cd{opacity:0;animation:cd 10s steps(1) infinite}"
    )
    clip = f'<defs><clipPath id="r"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>'
    return svg(W, H, clip + f'<g clip-path="url(#r)">{"".join(b)}</g>', style, title="Game over? Continue?")


# ------------------------------------------------------------- HIGH SCORES
def _get(url, token=None, data=None):
    import json
    import urllib.request

    headers = {"User-Agent": "profile-readme-retro", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=headers)
    raw = urllib.request.urlopen(req, timeout=30).read().decode()
    return raw if url.startswith("https://github.com/") else json.loads(raw)


def coletar_stats(usuario: str) -> dict:
    """Busca os numeros do perfil. Usa GraphQL com GITHUB_TOKEN; sem token, cai para a API publica."""
    import os
    import re

    token = os.environ.get("GITHUB_TOKEN")
    langs: dict[str, int] = {}
    if token:
        q = (
            'query($u:String!){user(login:$u){followers{totalCount} pullRequests{totalCount}'
            " repositories(ownerAffiliations:OWNER,isFork:false,first:100){totalCount nodes{stargazerCount"
            " languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}"
            " contributionsCollection{totalCommitContributions contributionCalendar{totalContributions}}}}"
        )
        u = _get("https://api.github.com/graphql", token, {"query": q, "variables": {"u": usuario}})["data"]["user"]
        repos = u["repositories"]["nodes"]
        for r in repos:
            for e in r["languages"]["edges"]:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
        st = {
            "contrib": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
            "commits": u["contributionsCollection"]["totalCommitContributions"],
            "repos": u["repositories"]["totalCount"],
            "seguidores": u["followers"]["totalCount"],
            "prs": u["pullRequests"]["totalCount"],
            "estrelas": sum(r["stargazerCount"] for r in repos),
        }
    else:
        user = _get(f"https://api.github.com/users/{usuario}")
        repos = [r for r in _get(f"https://api.github.com/users/{usuario}/repos?per_page=100") if not r["fork"]]
        for r in repos:
            if r["language"]:
                langs[r["language"]] = langs.get(r["language"], 0) + max(r["size"], 1)
        html = _get(f"https://github.com/users/{usuario}/contributions")
        m = re.search(r"([\d,.]+)\s+contributions?\s+in the last year", html)
        st = {
            "contrib": int(re.sub(r"\D", "", m.group(1))) if m else 0,
            "commits": None,
            "repos": len(repos),
            "seguidores": user["followers"],
            "prs": None,
            "estrelas": sum(r["stargazers_count"] for r in repos),
        }
    total = sum(langs.values()) or 1
    ordem = sorted(langs.items(), key=lambda kv: -kv[1])
    st["langs"] = [(k, v / total) for k, v in ordem if v / total >= 0.01][:6]  # esconde < 1%
    return st


def scores(st: dict):
    W, H = 1000, 330
    b = [pixel_box(0, 0, W, H, C["branco"], C["noite"], 4)]
    b.append(f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" fill="none" stroke="{C["azul"]}" stroke-width="4"/>')
    b.append(text("RANK  SCORE   NAME", 44, 36, 3, C["branco"]))
    linhas = [
        ("CONTRIBUIÇÕES/ANO", st["contrib"]),
        ("REPOSITÓRIOS", st["repos"]),
        ("COMMITS/ANO", st["commits"]),
        ("SEGUIDORES", st["seguidores"]),
        ("PULL REQUESTS", st["prs"]),
        ("ESTRELAS", st["estrelas"]),
    ]
    linhas = [l for l in linhas if l[1]][:5]  # some com valores vazios ou zero
    cores = [C["vermelho"], C["laranja"], C["amarelo"], C["verde_claro"], C["ciano"]]
    ordinais = ["1ST", "2ND", "3RD", "4TH", "5TH"]
    y = 86
    for i, (nome, val) in enumerate(linhas):
        g = (
            text(ordinais[i], 44, y, 3, cores[i])
            + text(f"{val:06d}", 44 + 6 * 18, y, 3, cores[i])
            + text(nome, 44 + 14 * 18, y, 2, cores[i], extra='transform="translate(0 3)"')
        )
        b.append(f'<g class="row" style="animation-delay:{0.2 + i * 0.25:.2f}s">{g}</g>')
        y += 44
    # linguagens
    lx = 650
    b.append(text("LINGUAGENS", lx, 36, 3, C["amarelo"], shadow=C["laranja"]))
    paleta = [C["verde_claro"], C["ciano"], C["amarelo"], C["laranja"], C["vermelho"], C["azul_claro"]]
    y = 86
    for i, (nome, frac) in enumerate(st["langs"]):
        b.append(text(nome[:12], lx, y, 2, C["branco"]))
        segs = max(1, round(frac * 14))
        for k in range(14):
            col = paleta[i % len(paleta)] if k < segs else C["cinza_esc"]
            b.append(f'<rect x="{lx + k * 22}" y="{y + 18}" width="18" height="10" fill="{col}"/>')
        b.append(text(f"{frac * 100:.0f}%", W - 40, y, 2, C["cinza_claro"], anchor="end"))
        y += 38
    b.append(scanlines(W, H, 0.12))
    style = "@keyframes in{from{opacity:0}to{opacity:1}}.row{animation:in .05s steps(1) backwards}"
    return svg(W, H, "".join(b), style, title="High scores do GitHub")


def main():
    import sys

    if "--stats" in sys.argv:  # usado pelo workflow: python tools/gerar_svgs.py --stats dist
        destino = Path(sys.argv[sys.argv.index("--stats") + 1])
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "scores.svg").write_text(scores(coletar_stats(USUARIO)), encoding="utf-8")
        print(f"{destino / 'scores.svg'} gerado")
        return
    OUT.mkdir(exist_ok=True)
    files = {"header": header(), "player": player(), "footer": footer()}
    for nome, titulo in SECOES.items():
        files[nome] = secao(titulo)
    for nome, conteudo in files.items():
        p = OUT / f"{nome}.svg"
        p.write_text(conteudo, encoding="utf-8")
        print(f"{p.name}: {len(conteudo) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
