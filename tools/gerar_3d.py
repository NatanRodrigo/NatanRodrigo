#!/usr/bin/env python3
"""Gera os SVGs do perfil no estilo 3D isometrico industrial (assets/3d/).

Uso:
  python tools/gerar_3d.py               # gera os SVGs estaticos em assets/3d/
  python tools/gerar_3d.py --stats dist  # gera dist/metricas-3d.svg (usado pelo workflow)

Tudo e SVG puro com animacao CSS, entao funciona dentro do README do GitHub.
Edite a secao CONFIG para trocar textos, projetos e cores.
"""
from __future__ import annotations

import math
import sys
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "assets" / "3d"

# ------------------------------------------------------------------ CONFIG
USUARIO = "NatanRodrigo"
NOME = "Natan Rodrigo"
CARGO = "Projetista Pleno · Automação Industrial"
CARGO2 = "& Desenvolvimento de Software"
LOCAL = "SETE LAGOAS · MG"
LEMA = "// do papel à operação: projetos, integração e código"
CHIPS = ["Automação Industrial", "Full-Stack", "Python · Java · C# · React"]

SOBRE = [
    ("CARGO", "Projetista Pleno"),
    ("EMPRESA", "Ambev"),
    ("BASE", "Sete Lagoas · MG"),
    ("FORMAÇÃO", "Ciência da Computação — Centro Universitário Una"),
    ("FOCO", "Automação industrial + desenvolvimento de software"),
]

# Piramide da automacao (ISA-95), de baixo para cima
PIRAMIDE = [
    ("CAMPO", "sensores · atuadores"),
    ("CONTROLE", "CLP · intertravamentos"),
    ("SUPERVISÃO", "SCADA · IHM"),
    ("GESTÃO", "MES · indicadores"),
    ("NEGÓCIO", "ERP · dados · nuvem"),
]

FLUXO = [
    ("01", "Levantamento", "entender o processo"),
    ("02", "Projeto", "especificar e desenhar"),
    ("03", "Execução", "montar e integrar"),
    ("04", "Operação", "colocar para rodar"),
    ("05", "Melhoria", "dados + software"),
]

SECOES = {
    "sec-sobre": ("01", "Sobre mim", "quem opera esta linha"),
    "sec-fluxo": ("02", "Como eu trabalho", "do papel à operação"),
    "sec-stack": ("03", "Stack de software", "ferramentas do dia a dia"),
    "sec-projetos": ("04", "Projetos em destaque", "automação, sistemas e web"),
    "sec-metricas": ("05", "Métricas", "atualizadas todo dia pelo GitHub Actions"),
    "sec-atividade": ("06", "Atividade", "contribuições do último ano"),
}

# (arquivo, titulo, tag, cor da tag, sigla no cubo, cor do cubo, descricao em ate 2 linhas, tecnologias)
PROJETOS = [
    ("proj-kaizen", "Kaizen — Gestão de Manutenção", "SISTEMA", "#22d3ee", "PCM", "#0891b2",
     ["Sistema de gestão de manutenção (PCM)", "pensado para alta performance."], ["Spring Boot", "React"]),
    ("proj-robo-email", "Robô de e-mail automático", "AUTOMAÇÃO", "#f59e0b", "PY", "#2563eb",
     ["Robô que envia e-mails de forma", "automática, sem trabalho manual."], ["Python"]),
    ("proj-limpa-email", "Automação para limpar e-mails", "AUTOMAÇÃO", "#f59e0b", "PY", "#2563eb",
     ["Script que apaga e-mails em massa", "e mantém a caixa de entrada limpa."], ["Python"]),
    ("proj-arqtool", "ArqTool — calculadora de serviços", "FERRAMENTA WEB", "#60a5fa", "JS", "#ca8a04",
     ["Calculadora web de serviços", "para montar orçamentos."], ["JavaScript"]),
    ("proj-chat", "Chat em tempo real", "WEB", "#60a5fa", "JS", "#ca8a04",
     ["Aplicação de chat com troca de", "mensagens em tempo real."], ["JavaScript"]),
    ("proj-jogo", "Jogo FPS / 3ª pessoa", "GAME DEV", "#a78bfa", "C#", "#7c3aed",
     ["Protótipo de jogo de tiro em", "primeira e terceira pessoa."], ["C#", "Unity"]),
]

COR_LINGUAGEM = {
    "Python": "#3b82f6", "Java": "#f97316", "C#": "#a855f7", "JavaScript": "#eab308",
    "TypeScript": "#38bdf8", "HTML": "#ef4444", "CSS": "#6366f1", "PHP": "#818cf8",
    "ShaderLab": "#14b8a6", "HLSL": "#0ea5e9", "Blade": "#f43f5e", "SCSS": "#ec4899",
}

P = {
    "texto": "#e2e8f0", "suave": "#94a3b8", "fraco": "#64748b", "ciano": "#22d3ee",
    "azul": "#3b82f6", "ambar": "#f59e0b", "laranja": "#f97316", "verde": "#22c55e",
    "vermelho": "#ef4444", "aco": "#334155", "aco_esc": "#1e293b", "tela": "#020617",
}
SANS = "'Segoe UI', Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'Courier New', monospace"

C30 = math.cos(math.radians(30))
S30 = 0.5


# ------------------------------------------------------------------ BASE
def tom(cor: str, f: float) -> str:
    """f > 0 clareia, f < 0 escurece."""
    r, g, b = (int(cor[i:i + 2], 16) for i in (1, 3, 5))
    if f >= 0:
        r, g, b = (round(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (round(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def txt(s, x, y, tam, cor, peso=400, fonte=SANS, anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fonte}" font-size="{tam}" font-weight="{peso}" '
            f'fill="{cor}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def largura(s: str, tam: float, mono=False) -> float:
    """Estimativa da largura do texto (sem medir fonte)."""
    return len(s) * tam * (0.61 if mono else 0.56)


def doc(w, h, corpo, titulo, defs="", css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(titulo)}"><title>{escape(titulo)}</title>'
            f'<defs>{defs}</defs><style>{css}</style>{corpo}</svg>')


def fundo(w, h, r=18, id_="bg", brilho=(0.78, 0.35)):
    defs = (
        f'<linearGradient id="{id_}g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#0f1a30"/><stop offset="1" stop-color="#080d19"/></linearGradient>'
        f'<pattern id="{id_}p" width="32" height="32" patternUnits="userSpaceOnUse">'
        f'<path d="M32 0H0V32" fill="none" stroke="#1a2640" stroke-width="1"/></pattern>'
        f'<radialGradient id="{id_}r" cx="{brilho[0]}" cy="{brilho[1]}" r=".55">'
        f'<stop offset="0" stop-color="#22d3ee" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>'
    )
    corpo = (
        f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#{id_}g)"/>'
        f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#{id_}p)" opacity=".6"/>'
        f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#{id_}r)"/>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="none" stroke="#24324f"/>'
    )
    return defs, corpo


def extrudado(s, x, y, tam, cor_topo, cor_lado, camadas=6, peso=800, anchor="start", fonte=SANS):
    """Texto com profundidade: copias deslocadas formam a lateral do bloco."""
    out = []
    for i in range(camadas, 0, -1):
        out.append(txt(s, x + i * 0.9, y + i * 0.9, tam, tom(cor_lado, -0.08 * i), peso, fonte, anchor))
    out.append(txt(s, x, y, tam, cor_topo, peso, fonte, anchor))
    return "".join(out)


CSS_BASE = """
@keyframes pisca{0%,49%{opacity:1}50%,100%{opacity:.18}}
@keyframes pulso{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes fluxo{to{stroke-dashoffset:-40}}
@keyframes flutua{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
.led{animation:pisca 1.6s infinite}
.pulso{animation:pulso 2.4s ease-in-out infinite}
.dados{stroke-dasharray:4 6;animation:fluxo 1.6s linear infinite}
"""


# ------------------------------------------------------------------ ISOMETRIA
class Iso:
    """Projecao isometrica: x vai para direita-baixo, y para esquerda-baixo, z para cima."""

    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def p(self, x, y, z=0.0):
        return (self.ox + (x - y) * C30 * self.s, self.oy + (x + y) * S30 * self.s - z * self.s)

    def pts(self, *v):
        return " ".join(f"{a:.1f},{b:.1f}" for a, b in (self.p(*q) for q in v))

    def poly(self, pts, fill, extra=""):
        return f'<polygon points="{self.pts(*pts)}" fill="{fill}" {extra}/>'

    def caixa(self, x, y, z, w, d, h, cor, topo=None, borda=None, extra=""):
        e = f'stroke="{borda}" stroke-width="1" stroke-linejoin="round"' if borda else ""
        topo = topo or tom(cor, 0.22)
        f_topo = [(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)]
        f_dir = [(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)]
        f_esq = [(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)]
        return (f"<g {extra}>" + self.poly(f_esq, tom(cor, -0.38), e) + self.poly(f_dir, cor, e)
                + self.poly(f_topo, topo, e) + "</g>")

    def _m(self, a, b, c, d, x, y, z):
        ex, ey = self.p(x, y, z)
        return f"matrix({a:.4f},{b:.4f},{c:.4f},{d:.4f},{ex:.2f},{ey:.2f})"

    def face_y(self, x, y, z):
        """Plano y=const (face esquerda-frente). Origem no canto superior esquerdo, unidades do mundo."""
        return self._m(C30 * self.s, S30 * self.s, 0, self.s, x, y, z)

    def face_x(self, x, y, z):
        """Plano x=const (face direita). Leitura no sentido -y."""
        return self._m(C30 * self.s, -S30 * self.s, 0, self.s, x, y, z)

    def face_z(self, x, y, z):
        """Plano horizontal (topo). u segue x, v segue y."""
        return self._m(C30 * self.s, S30 * self.s, -C30 * self.s, S30 * self.s, x, y, z)

    def linha(self, a, b, cor, w=1.0, extra=""):
        (x1, y1), (x2, y2) = self.p(*a), self.p(*b)
        return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{cor}" stroke-width="{w}" {extra}/>'

    def caminho(self, pts, cor, w=1.0, extra=""):
        return f'<polyline points="{self.pts(*pts)}" fill="none" stroke="{cor}" stroke-width="{w}" {extra}/>'


def cubo_icone(iso: Iso, cor, tam=1.0):
    return iso.caixa(0, 0, 0, tam, tam, tam, cor, borda=tom(cor, 0.35))


# ------------------------------------------------------------------ HERO
def hero():
    W, H = 1280, 470
    defs, corpo = fundo(W, H, 22, "h", brilho=(0.76, 0.42))
    defs += (
        '<linearGradient id="nome" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#a5f3fc"/></linearGradient>'
        '<linearGradient id="traco" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="sombra" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#22d3ee" stop-opacity=".22"/>'
        '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>'
    )
    css = CSS_BASE + """
@keyframes esteira{from{transform:translate(0,0);opacity:0}6%{opacity:1}92%{opacity:1}to{transform:translate(164.5px,95px);opacity:0}}
@keyframes lona{to{transform:translateX(.8px)}}
@keyframes ombro{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(4deg)}}
@keyframes cotovelo{0%,100%{transform:rotate(5deg)}50%{transform:rotate(-5deg)}}
@keyframes cortina{0%,100%{opacity:.15}50%{opacity:.85}}
.caixa{animation:esteira 9s linear infinite}
.lona{animation:lona .5s linear infinite}
.cortina{animation:cortina 1.2s ease-in-out infinite}
.entra{animation:flutua 6s ease-in-out infinite}
"""
    b = [corpo]

    # ---------- texto
    b.append('<g class="entra">')
    b.append(f'<rect x="60" y="74" width="{largura("SISTEMA ONLINE · " + LOCAL, 12, True) + 64:.0f}" height="30" rx="15" '
             f'fill="#0b1324" stroke="#24324f"/>')
    b.append(f'<circle cx="80" cy="89" r="5" fill="{P["verde"]}" class="pulso"/>')
    b.append(f'<circle cx="80" cy="89" r="9" fill="none" stroke="{P["verde"]}" stroke-opacity=".35"/>')
    b.append(txt(f"SISTEMA ONLINE · {LOCAL}", 96, 93.5, 12, P["suave"], 600, MONO, extra='letter-spacing="1.5"'))
    b.append("</g>")
    b.append(extrudado(NOME, 60, 180, 66, "url(#nome)", "#155e75", camadas=7))
    b.append(txt(CARGO, 62, 232, 26, P["texto"], 600))
    b.append(txt(CARGO2, 62, 268, 26, P["ciano"], 600))
    b.append('<rect x="62" y="290" width="420" height="2" fill="url(#traco)"/>')
    b.append(txt(LEMA, 62, 322, 15, P["suave"], 400, MONO))
    x = 62
    for i, c in enumerate(CHIPS):
        w = largura(c, 13) + 30
        cor = [P["ambar"], P["ciano"], "#a78bfa"][i % 3]
        b.append(f'<rect x="{x}" y="346" width="{w:.0f}" height="32" rx="8" fill="{cor}" fill-opacity=".1" '
                 f'stroke="{cor}" stroke-opacity=".55"/>')
        b.append(f'<rect x="{x}" y="378" width="{w:.0f}" height="4" rx="2" fill="{cor}" fill-opacity=".35"/>')
        b.append(txt(c, x + w / 2, 367, 13, cor, 600, anchor="middle"))
        x += w + 12

    # ---------- cena isometrica
    iso = Iso(985, 150, 20)
    b.append('<ellipse cx="1010" cy="300" rx="300" ry="150" fill="url(#sombra)"/>')

    # piso
    b.append(iso.caixa(0, 0, -0.5, 14, 10, 0.5, "#16223b", topo="#131e35", borda="#26365a"))
    for i in range(1, 14):
        b.append(iso.linha((i, 0, 0), (i, 10, 0), "#1f2d4b"))
    for j in range(1, 10):
        b.append(iso.linha((0, j, 0), (14, j, 0), "#1f2d4b"))
    b.append(f'<g transform="{iso.face_z(0.5, 9.2, 0)}">'
             f'<text x="0" y="0" font-family="{SANS}" font-size=".62" font-weight="800" fill="#263a63" '
             f'letter-spacing=".05">CÉLULA 01</text></g>')
    # cerca de seguranca da celula do robo
    b.append(iso.caminho([(5.3, 7.1, 0), (8.6, 7.1, 0), (8.6, 9.8, 0), (5.3, 9.8, 0), (5.3, 7.1, 0)],
                         P["ambar"], 2, 'stroke-dasharray="6 5" opacity=".75"'))
    # cabos de dados no piso
    cabo = 'stroke-linecap="round" class="dados" opacity=".9"'
    b.append(iso.caminho([(3.7, 2.6, 0), (10.85, 2.6, 0), (10.85, 1.6, 0)], "#0e7490", 3, 'opacity=".5"'))
    b.append(iso.caminho([(3.7, 2.6, 0), (10.85, 2.6, 0), (10.85, 1.6, 0)], P["ciano"], 1.6, cabo))
    b.append(iso.caminho([(1.4, 2.3, 0), (1.4, 8.4, 0), (5.9, 8.4, 0)], "#0e7490", 3, 'opacity=".5"'))
    b.append(iso.caminho([(1.4, 2.3, 0), (1.4, 8.4, 0), (5.9, 8.4, 0)], P["ciano"], 1.6, cabo))

    # painel eletrico / CLP
    b.append(iso.caixa(0.6, 0.6, 0, 3, 1.6, 6, "#3b4a63", borda="#55678a"))
    f = [f'<g transform="{iso.face_y(0.6, 2.2, 6)}">',
         '<rect x=".12" y=".12" width="2.76" height="5.76" fill="#1b2538" stroke="#46587a" stroke-width=".04"/>',
         f'<text x=".3" y=".55" font-family="{MONO}" font-size=".3" font-weight="700" fill="{P["ciano"]}">PLC-01</text>',
         '<rect x=".3" y=".75" width="2.4" height="1.7" fill="#070c18" stroke="#334155" stroke-width=".03"/>']
    cores_led = [P["verde"], P["ambar"], P["ciano"], P["verde"], P["vermelho"], P["verde"]]
    for k in range(6):
        mx = 0.36 + k * 0.39
        f.append(f'<rect x="{mx:.2f}" y=".85" width=".32" height="1.5" fill="#1e293b" stroke="#475569" stroke-width=".02"/>')
        for r in range(3):
            f.append(f'<circle cx="{mx + 0.16:.2f}" cy="{1.05 + r * 0.22:.2f}" r=".055" fill="{cores_led[(k + r) % 6]}" '
                     f'class="led" style="animation-delay:-{(k * 0.37 + r * 0.61) % 1.6:.2f}s"/>')
        f.append(f'<rect x="{mx + 0.06:.2f}" y="1.85" width=".2" height=".38" fill="#0f172a"/>')
    f.append('<rect x=".3" y="2.7" width="2.4" height="1.1" fill="#070c18" stroke="#334155" stroke-width=".03"/>')
    for k in range(12):
        f.append(f'<rect x="{0.4 + k * 0.19:.2f}" y="2.82" width=".12" height=".5" fill="#64748b"/>')
        f.append(f'<rect x="{0.4 + k * 0.19:.2f}" y="3.38" width=".12" height=".3" fill="{["#ef4444", "#3b82f6", "#e2e8f0"][k % 3]}" opacity=".7"/>')
    for k in range(5):
        f.append(f'<rect x=".5" y="{4.25 + k * 0.25:.2f}" width="2" height=".08" rx=".04" fill="#0b1220"/>')
    f.append('<rect x="2.55" y="2.9" width=".1" height=".7" rx=".05" fill="#94a3b8"/>')
    f.append("</g>")
    b.append("".join(f))
    # torre de sinalizacao
    b.append(iso.caixa(2.9, 1.0, 6, 0.35, 0.35, 0.25, "#475569"))
    b.append(iso.caixa(2.9, 1.0, 6.25, 0.35, 0.35, 0.3, "#7f1d1d"))
    b.append(iso.caixa(2.9, 1.0, 6.55, 0.35, 0.35, 0.3, "#78350f"))
    b.append(iso.caixa(2.9, 1.0, 6.85, 0.35, 0.35, 0.3, "#16a34a", extra='class="pulso"'))

    # IHM / supervisorio
    b.append(iso.caixa(10.6, 0.95, 0, 0.5, 0.5, 2.2, "#334155"))
    b.append(iso.caixa(9, 0.8, 2.2, 4, 0.35, 2.8, "#273449", borda="#4a5d82"))
    s = [f'<g transform="{iso.face_y(9, 1.15, 5.0)}">',
         f'<rect x=".14" y=".14" width="3.72" height="2.52" fill="{P["tela"]}"/>',
         '<rect x=".14" y=".14" width="3.72" height=".3" fill="#0c4a6e"/>',
         f'<text x=".24" y=".36" font-family="{MONO}" font-size=".19" font-weight="700" fill="#e0f2fe">SCADA · LINHA 01</text>',
         f'<circle cx="3.66" cy=".29" r=".07" fill="{P["verde"]}" class="led"/>',
         '<polyline points=".3,1.9 .55,1.55 .8,1.7 1.05,1.15 1.3,1.35 1.55,.95 1.8,1.2" fill="none" '
         f'stroke="{P["verde"]}" stroke-width=".05" stroke-linejoin="round"/>',
         '<polyline points=".3,2.1 .55,2.0 .8,2.05 1.05,1.85 1.3,1.95 1.55,1.75 1.8,1.8" fill="none" '
         f'stroke="{P["ambar"]}" stroke-width=".04" stroke-linejoin="round" opacity=".8"/>',
         '<line x1=".3" y1="2.35" x2="1.85" y2="2.35" stroke="#1e3a5f" stroke-width=".03"/>']
    codigo = [(0, 0.9, "#c084fc"), (0.15, 1.2, "#22d3ee"), (0.15, 0.7, "#e2e8f0"), (0.3, 1.0, "#86efac"),
              (0.15, 0.5, "#e2e8f0"), (0, 0.8, "#c084fc"), (0.15, 1.1, "#22d3ee"), (0.3, 0.6, "#fbbf24")]
    for k, (ind, w, cor) in enumerate(codigo):
        s.append(f'<rect x="{2.05 + ind:.2f}" y="{0.62 + k * 0.22:.2f}" width="{w:.2f}" height=".09" rx=".04" '
                 f'fill="{cor}" opacity=".85"/>')
    s.append(f'<rect x="2.05" y="{0.62 + 8 * 0.22:.2f}" width=".12" height=".14" fill="{P["ciano"]}" class="led"/>')
    s.append("</g>")
    b.append("".join(s))

    # portico com cortina de luz (poste de tras)
    b.append(iso.caixa(10.3, 4.05, 0, 0.3, 0.3, 3.0, "#475569"))

    # esteira
    for lx in (2.3, 7.3, 12.3):
        for ly in (4.6, 6.15):
            b.append(iso.caixa(lx, ly, 0, 0.28, 0.28, 0.9, "#334155"))
    b.append(iso.caixa(2, 4.5, 0.9, 11, 2, 0.5, "#3b4a63", topo="#4b5d7e", borda="#5b6f96"))
    lona = [f'<g transform="{iso.face_z(2.1, 4.62, 1.4)}">',
            '<clipPath id="clipLona"><rect width="10.8" height="1.76"/></clipPath>',
            '<rect width="10.8" height="1.76" fill="#0b1220"/>',
            '<g clip-path="url(#clipLona)"><g class="lona">']
    for k in range(-1, 15):
        lona.append(f'<rect x="{k * 0.8:.2f}" y="0" width=".08" height="1.76" fill="#1e293b"/>')
    lona.append("</g></g></g>")
    b.append("".join(lona))
    faixa = [f'<g transform="{iso.face_y(2, 6.5, 1.4)}">',
             '<clipPath id="clipFaixa"><rect x=".1" y=".12" width="10.8" height=".26"/></clipPath>',
             '<g clip-path="url(#clipFaixa)"><rect x=".1" y=".12" width="10.8" height=".26" fill="#111827"/>']
    for k in range(40):
        faixa.append(f'<polygon points="{k * 0.3:.2f},.4 {k * 0.3 + 0.15:.2f},.4 {k * 0.3 + 0.41:.2f},.1 '
                     f'{k * 0.3 + 0.26:.2f},.1" fill="{P["ambar"]}"/>')
    faixa.append("</g></g>")
    b.append("".join(faixa))

    # caixas andando na esteira
    for k in range(3):
        b.append(f'<g class="caixa" style="animation-delay:-{k * 3}s">'
                 + iso.caixa(2.3, 5.0, 1.4, 1, 1, 1, "#d97706", topo="#fbbf24", borda="#fcd34d")
                 + f'<g transform="{iso.face_y(2.3, 6.0, 2.4)}"><rect x=".15" y=".35" width=".7" height=".12" fill="#78350f" opacity=".6"/>'
                 + '<rect x=".15" y=".55" width=".45" height=".1" fill="#78350f" opacity=".6"/></g></g>')

    # portico (poste da frente, travessa e cortina de luz)
    for k in range(6):
        b.append(iso.linha((10.45, 4.35, 1.55 + k * 0.25), (10.45, 6.65, 1.55 + k * 0.25), "#f43f5e", 1.2,
                           f'class="cortina" style="animation-delay:-{k * 0.2:.1f}s"'))
    b.append(iso.caixa(10.3, 6.65, 0, 0.3, 0.3, 3.0, "#475569"))
    b.append(iso.caixa(10.3, 4.05, 3.0, 0.3, 2.9, 0.3, "#64748b"))

    # robo
    b.append(iso.caixa(5.9, 7.5, 0, 2, 2, 0.4, "#334155", borda="#4b5d7e"))
    b.append(iso.caixa(6.3, 7.9, 0.4, 1.2, 1.2, 1.0, "#ea580c", topo="#fb923c", borda="#fdba74"))
    ombro, cot, pulso_, ponta = iso.p(6.9, 8.5, 1.8), iso.p(6.9, 7.1, 4.3), iso.p(6.9, 5.5, 3.9), iso.p(6.9, 5.5, 2.75)

    def segmento(a, c, w):
        return (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{c[0]:.1f}" y2="{c[1]:.1f}" stroke="#9a3412" '
                f'stroke-width="{w + 4}" stroke-linecap="round"/>'
                f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{c[0]:.1f}" y2="{c[1]:.1f}" stroke="#f97316" '
                f'stroke-width="{w}" stroke-linecap="round"/>'
                f'<line x1="{a[0] - 3:.1f}" y1="{a[1] - 2:.1f}" x2="{c[0] - 3:.1f}" y2="{c[1] - 2:.1f}" stroke="#fdba74" '
                f'stroke-width="2.5" stroke-linecap="round" opacity=".8"/>')

    def junta(pt, r):
        return (f'<circle cx="{pt[0]:.1f}" cy="{pt[1]:.1f}" r="{r}" fill="#1e293b" stroke="#fb923c" stroke-width="3"/>'
                f'<circle cx="{pt[0]:.1f}" cy="{pt[1]:.1f}" r="3" fill="{P["ciano"]}" class="pulso"/>')

    b.append(f'<g style="transform-box:view-box;transform-origin:{ombro[0]:.1f}px {ombro[1]:.1f}px;'
             f'animation:ombro 5s ease-in-out infinite">')
    b.append(segmento(ombro, cot, 15))
    b.append(f'<g style="transform-box:view-box;transform-origin:{cot[0]:.1f}px {cot[1]:.1f}px;'
             f'animation:cotovelo 5s ease-in-out infinite">')
    b.append(segmento(cot, pulso_, 12))
    b.append(f'<line x1="{pulso_[0]:.1f}" y1="{pulso_[1]:.1f}" x2="{ponta[0]:.1f}" y2="{ponta[1]:.1f}" '
             f'stroke="#cbd5e1" stroke-width="7" stroke-linecap="round"/>')
    b.append(f'<path d="M{ponta[0] - 9:.1f} {ponta[1] + 2:.1f}h18M{ponta[0] - 9:.1f} {ponta[1] + 2:.1f}v9'
             f'M{ponta[0] + 9:.1f} {ponta[1] + 2:.1f}v9" stroke="#94a3b8" stroke-width="3.5" fill="none" '
             f'stroke-linecap="round"/>')
    b.append(junta(pulso_, 8))
    b.append("</g>")
    b.append(junta(cot, 10))
    b.append("</g>")
    b.append(junta(ombro, 12))

    # etiquetas flutuantes
    for (px, py, pz), rot, cor in [((2.1, 1.4, 7.4), "CLP", P["verde"]), ((11, 0.95, 5.4), "IHM", P["ciano"]),
                                   ((6.9, 8.6, 4.9), "ROBÔ R1", P["ambar"])]:
        x0, y0 = iso.p(px, py, pz)
        w = largura(rot, 11, True) + 26
        b.append(f'<g class="entra" style="animation-delay:-{len(rot)}s">'
                 f'<rect x="{x0 - w / 2:.1f}" y="{y0 - 24:.1f}" width="{w:.0f}" height="20" rx="10" fill="#0b1324" '
                 f'stroke="{cor}" stroke-opacity=".6"/>'
                 f'<circle cx="{x0 - w / 2 + 11:.1f}" cy="{y0 - 14:.1f}" r="3" fill="{cor}" class="pulso"/>'
                 + txt(rot, x0 + 5, y0 - 10, 11, P["texto"], 700, MONO, "middle") + "</g>")

    return doc(W, H, "".join(b), f"{NOME} — {CARGO} {CARGO2}", defs, css)


# ------------------------------------------------------------------ SECOES
def secao(num, titulo, sub):
    W, H = 1280, 76
    b = []
    iso = Iso(30, 14, 17)
    b.append(iso.caixa(0, 0, 0, 1, 1, 1, "#0891b2", topo="#22d3ee", borda="#67e8f9"))
    b.append(txt(num, 76, 47, 15, P["ciano"], 700, MONO))
    b.append(extrudado(titulo, 104, 50, 30, P["texto"], "#155e75", camadas=4, peso=800))
    x = 104 + largura(titulo, 30) * 1.05 + 22
    b.append(txt(f"// {sub}", x, 48, 14, P["fraco"], 400, MONO))
    x2 = x + largura(f"// {sub}", 14, True) + 20
    b.append(f'<linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".7"/>'
             f'<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>')
    b.append(f'<rect x="{x2:.0f}" y="42" width="{max(W - x2 - 20, 0):.0f}" height="2" fill="url(#l)"/>')
    b.append(f'<circle cx="{x2:.0f}" cy="43" r="4" fill="{P["ciano"]}" class="pulso"/>')
    return doc(W, H, "".join(b), titulo, css=CSS_BASE)


# ------------------------------------------------------------------ SOBRE
def sobre():
    W, H = 1280, 360
    defs, corpo = fundo(W, H, 18, "s", brilho=(0.72, 0.5))
    b = [corpo]
    y = 66
    for k, v in SOBRE:
        b.append(f'<rect x="56" y="{y - 20}" width="4" height="28" rx="2" fill="{P["ciano"]}" opacity=".7"/>')
        b.append(txt(k, 74, y - 8, 11, P["ciano"], 700, MONO, extra='letter-spacing="2"'))
        b.append(txt(v, 74, y + 12, 19, P["texto"], 600))
        y += 58

    # piramide da automacao
    iso = Iso(842, 132, 21)
    cores = ["#1e3a8a", "#1d4ed8", "#0369a1", "#0891b2", "#06b6d4"]
    b.append('<radialGradient id="pg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#22d3ee" stop-opacity=".25"/>'
             '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>')
    b.append('<ellipse cx="842" cy="290" rx="190" ry="60" fill="url(#pg)"/>')
    rotulos = []
    for i, (nome, desc) in enumerate(PIRAMIDE):
        w = 7 - i * 1.3
        x0 = 3.5 - w / 2
        z = i * 0.95
        b.append(iso.caixa(x0, x0, z, w, w, 0.55, cores[i], topo=tom(cores[i], 0.3), borda=tom(cores[i], 0.45)))
        px, py = iso.p(x0 + w, x0, z + 0.27)
        rotulos.append((px, py, nome, desc, i))
    # pulso de dados subindo pelo centro
    base, topo_ = iso.p(3.5, 3.5, 0.6), iso.p(3.5, 3.5, 4.6)
    b.append(f'<line x1="{base[0]:.1f}" y1="{base[1]:.1f}" x2="{topo_[0]:.1f}" y2="{topo_[1]:.1f}" stroke="#a5f3fc" '
             f'stroke-width="2" class="dados" style="animation-direction:reverse"/>')
    for px, py, nome, desc, i in rotulos:
        lx = 1050
        ly = 262 - i * 44
        b.append(f'<path d="M{px + 4:.1f} {py:.1f}H{lx - 40}L{lx - 10} {ly - 4}" stroke="#334155" '
                 f'stroke-dasharray="2 3" fill="none"/>')
        b.append(f'<circle cx="{px + 4:.1f}" cy="{py:.1f}" r="3" fill="{tom(cores[i], 0.5)}"/>')
        b.append(txt(nome, lx, ly, 12, P["texto"], 800, MONO, extra='letter-spacing="1"'))
        b.append(txt(desc, lx, ly + 15, 12, P["fraco"], 400))
    # chave "OT <-> IT"
    b.append('<path d="M640 300 v8 h400 v-8" stroke="#475569" fill="none"/>')
    b.append(txt("OT  ⟷  IT : faço a ponte entre o chão de fábrica e o software", 840, 332, 13, P["suave"], 600,
                 anchor="middle"))
    return doc(W, H, "".join(b), "Sobre mim", defs, CSS_BASE)


# ------------------------------------------------------------------ FLUXO
def fluxo():
    W, H = 1280, 290
    defs, corpo = fundo(W, H, 18, "f", brilho=(0.5, 0.3))
    css = CSS_BASE + "@keyframes seta{0%{opacity:.2;transform:translateX(-6px)}50%{opacity:1}100%{opacity:.2;transform:translateX(6px)}}" \
                     ".seta{animation:seta 1.8s ease-in-out infinite}"
    b = [corpo]
    cores = ["#0891b2", "#0284c7", "#2563eb", "#7c3aed", "#d97706"]
    passo = 236
    for i, (num, nome, desc) in enumerate(FLUXO):
        cx = 168 + i * passo
        h = 1.0 + i * 0.45
        iso = Iso(cx, 150 - h * 22 + 22, 22)
        b.append(f'<ellipse cx="{cx}" cy="{iso.p(1.1, 1.1, 0)[1] + 22:.0f}" rx="70" ry="16" fill="#000" opacity=".35"/>')
        b.append(f'<g class="entra" style="animation-delay:-{i * 1.1:.1f}s">')
        b.append(iso.caixa(0, 0, 0, 2.2, 2.2, h, cores[i], topo=tom(cores[i], 0.3), borda=tom(cores[i], 0.5)))
        b.append(f'<g transform="{iso.face_z(0, 0, h)}"><text x="1.1" y="1.4" font-family="{MONO}" font-size=".85" '
                 f'font-weight="800" fill="#ffffff" text-anchor="middle" opacity=".92">{num}</text></g>')
        b.append("</g>")
        ty = 236
        b.append(txt(nome, cx, ty, 19, P["texto"], 700, anchor="middle"))
        b.append(txt(desc, cx, ty + 22, 13, P["fraco"], 400, MONO, "middle"))
        if i < len(FLUXO) - 1:
            ax = cx + passo / 2
            b.append(f'<g class="seta" style="animation-delay:-{i * 0.3:.1f}s">'
                     f'<path d="M{ax - 10} 130 l12 10 l-12 10" stroke="{P["ciano"]}" stroke-width="3" fill="none" '
                     f'stroke-linecap="round" stroke-linejoin="round"/></g>')
    return doc(W, H, "".join(b), "Como eu trabalho: do papel à operação", defs, css)


# ------------------------------------------------------------------ PROJETOS
def projeto(titulo, tag, cor_tag, sigla, cor_cubo, desc, techs):
    W, H = 620, 190
    defs, corpo = fundo(W, H, 16, "p", brilho=(0.15, 0.5))
    b = [corpo]
    iso = Iso(96, 92, 28)
    b.append('<ellipse cx="96" cy="152" rx="58" ry="12" fill="#000" opacity=".4"/>')
    b.append('<g class="entra">')
    b.append(iso.caixa(0, 0, 0, 2, 2, 2, cor_cubo, topo=tom(cor_cubo, 0.35), borda=tom(cor_cubo, 0.55)))
    b.append(f'<g transform="{iso.face_y(0, 2, 2)}"><text x="1" y="1.25" font-family="{MONO}" font-size=".72" '
             f'font-weight="800" fill="#ffffff" text-anchor="middle" opacity=".9">{escape(sigla)}</text></g>')
    b.append(f'<g transform="{iso.face_x(2, 2, 2)}">'
             + "".join(f'<circle cx="{0.4 + k * 0.4:.1f}" cy="1.6" r=".08" fill="{[P["verde"], P["ambar"], P["ciano"]][k]}" '
                       f'class="led" style="animation-delay:-{k * 0.5}s"/>' for k in range(3)) + "</g>")
    b.append("</g>")
    x = 196
    w = largura(tag, 11, True) + 22
    b.append(f'<rect x="{x}" y="30" width="{w:.0f}" height="22" rx="6" fill="{cor_tag}" fill-opacity=".12" '
             f'stroke="{cor_tag}" stroke-opacity=".5"/>')
    b.append(txt(tag, x + w / 2, 45, 11, cor_tag, 700, MONO, "middle", 'letter-spacing="1"'))
    b.append(txt("↗", W - 30, 50, 20, P["fraco"], 400, anchor="middle"))
    b.append(txt(titulo, x, 84, 21, P["texto"], 700))
    for k, linha in enumerate(desc):
        b.append(txt(linha, x, 112 + k * 21, 15, P["suave"]))
    tx = x
    for t in techs:
        tw = largura(t, 12, True) + 20
        b.append(f'<rect x="{tx:.0f}" y="150" width="{tw:.0f}" height="24" rx="12" fill="#0b1324" stroke="#2a3a5c"/>')
        b.append(txt(t, tx + tw / 2, 166, 12, P["texto"], 500, MONO, "middle"))
        tx += tw + 8
    return doc(W, H, "".join(b), titulo, defs, CSS_BASE + ".entra{animation:flutua 5s ease-in-out infinite}")


# ------------------------------------------------------------------ METRICAS (workflow)
def metricas(st: dict):
    W, H = 1280, 360
    defs, corpo = fundo(W, H, 18, "m", brilho=(0.78, 0.55))
    b = [corpo]

    def fmt(v):
        return "—" if v is None else f"{v:,}".replace(",", ".")

    kpis = [("CONTRIBUIÇÕES", "último ano", st.get("contrib"), P["ciano"]),
            ("COMMITS", "último ano", st.get("commits"), P["verde"]),
            ("REPOSITÓRIOS", "públicos", st.get("repos"), P["azul"]),
            ("SEGUIDORES", "no GitHub", st.get("seguidores"), "#a78bfa"),
            ("PULL REQUESTS", "abertos por mim", st.get("prs"), P["ambar"]),
            ("ESTRELAS", "nos repositórios", st.get("estrelas"), "#f472b6")]
    for i, (rot, sub, val, cor) in enumerate(kpis):
        cx, cy = 44 + (i % 3) * 196, 40 + (i // 3) * 150
        # bloco com espessura (lateral e base escuras)
        b.append(f'<polygon points="{cx},{cy + 120} {cx + 180},{cy + 120} {cx + 188},{cy + 128} {cx + 8},{cy + 128}" '
                 f'fill="{tom(cor, -0.7)}"/>')
        b.append(f'<polygon points="{cx + 180},{cy} {cx + 188},{cy + 8} {cx + 188},{cy + 128} {cx + 180},{cy + 120}" '
                 f'fill="{tom(cor, -0.55)}"/>')
        b.append(f'<rect x="{cx}" y="{cy}" width="180" height="120" rx="4" fill="#0e1729" stroke="{cor}" stroke-opacity=".45"/>')
        b.append(f'<rect x="{cx}" y="{cy}" width="180" height="3" fill="{cor}"/>')
        b.append(txt(rot, cx + 16, cy + 30, 11, cor, 700, MONO, extra='letter-spacing="1.5"'))
        b.append(txt(fmt(val), cx + 16, cy + 78, 40, P["texto"], 800))
        b.append(txt(sub, cx + 16, cy + 102, 12, P["fraco"]))

    # grafico 3D de linguagens
    langs = st.get("langs") or []
    b.append(txt("LINGUAGENS MAIS USADAS", 690, 52, 12, P["ciano"], 700, MONO, extra='letter-spacing="2"'))
    if langs:
        iso = Iso(800, 205, 22)
        b.append(iso.caixa(-0.4, -0.4, -0.3, len(langs) * 1.6 + 0.2, 1.8, 0.3, "#16223b", topo="#131e35", borda="#26365a"))
        maior = max(p for _, p in langs)
        for i, (nome, pct) in enumerate(langs):
            h = 0.3 + 3.9 * pct / maior
            cor = COR_LINGUAGEM.get(nome, "#22d3ee")
            x0 = i * 1.6
            b.append(f'<g class="pulso" style="animation-duration:4s;animation-delay:-{i * 0.6:.1f}s;opacity:1">'
                     + iso.caixa(x0, 0, 0, 1, 1, h, cor, topo=tom(cor, 0.35), borda=tom(cor, 0.5)) + "</g>")
            tx, ty = iso.p(x0 + 0.5, 0.5, h)
            b.append(txt(f"{pct * 100:.0f}%", tx, ty - 10, 13, P["texto"], 800, MONO, "middle"))
            ly = 96 + i * 34
            b.append(f'<rect x="1046" y="{ly - 12}" width="14" height="14" rx="3" fill="{cor}"/>')
            b.append(txt(nome, 1070, ly, 14, P["texto"], 600))
            b.append(txt(f"{pct * 100:.1f}%", 1230, ly, 13, P["suave"], 500, MONO, "end"))
    else:
        b.append(txt("sem dados de linguagem", 690, 90, 14, P["fraco"]))
    return doc(W, H, "".join(b), "Métricas do GitHub", defs,
               CSS_BASE + ".pulso{animation-name:none}")


# ------------------------------------------------------------------ RODAPE
def rodape():
    W, H = 1280, 210
    defs, corpo = fundo(W, H, 18, "r", brilho=(0.5, 0.2))
    css = CSS_BASE + "@keyframes anda{from{transform:translateX(-120px)}to{transform:translateX(1300px)}}" \
                     ".anda{animation:anda 14s linear infinite}"
    b = [corpo]
    b.append(extrudado("Vamos conectar?", 640, 78, 38, P["texto"], "#155e75", camadas=5, anchor="middle"))
    b.append(txt("Automação industrial · Software · Integração de dados", 640, 110, 16, P["suave"], 500, anchor="middle"))
    b.append(txt("▶ clique aqui para falar comigo no LinkedIn", 640, 138, 13, P["ciano"], 600, MONO, "middle"))
    # esteira lateral
    b.append('<rect x="0" y="168" width="1280" height="14" fill="#1e293b"/>')
    b.append('<rect x="0" y="182" width="1280" height="6" fill="#0b1220"/>')
    for k in range(0, 1280, 26):
        b.append(f'<circle cx="{k + 13}" cy="175" r="4" fill="#334155" stroke="#475569"/>')
    for k in range(4):
        b.append(f'<g class="anda" style="animation-delay:-{k * 3.5}s">'
                 f'<polygon points="0,168 34,168 42,160 8,160" fill="#fbbf24"/>'
                 f'<polygon points="34,168 42,160 42,128 34,136" fill="#b45309"/>'
                 f'<rect x="0" y="136" width="34" height="32" fill="#d97706"/>'
                 f'<rect x="6" y="146" width="22" height="4" fill="#78350f" opacity=".6"/></g>')
    clip = f'<clipPath id="rc"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
    return doc(W, H, f'<g clip-path="url(#rc)">{"".join(b)}</g>', "Vamos conectar no LinkedIn", defs + clip, css)


# ------------------------------------------------------------------ MAIN
def salvar(nome, conteudo, pasta=SAIDA):
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / f"{nome}.svg").write_text(conteudo, encoding="utf-8")
    print("ok", pasta / f"{nome}.svg")


def main():
    if "--stats" in sys.argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from gerar_svgs import coletar_stats
        destino = Path(sys.argv[sys.argv.index("--stats") + 1])
        salvar("metricas-3d", metricas(coletar_stats(USUARIO)), destino)
        return
    salvar("hero", hero())
    salvar("sobre", sobre())
    salvar("fluxo", fluxo())
    salvar("rodape", rodape())
    for nome, (num, titulo, sub) in SECOES.items():
        salvar(nome, secao(num, titulo, sub))
    for arq, titulo, tag, cor_tag, sigla, cor_cubo, desc, techs in PROJETOS:
        salvar(arq, projeto(titulo, tag, cor_tag, sigla, cor_cubo, desc, techs))


if __name__ == "__main__":
    main()
