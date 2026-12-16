"""Gera assets/logo.svg, print.png e demo.gif com PIL (cena da prancheta).

Os dados (paleta, tema, palavras-chave) vêm da demo real do núcleo.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from prancheta import core  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
DEMO = core.demo()
CORES = [p["hex"] for p in DEMO["paleta"]]


def fonte(tamanho, negrito=False):
    nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
             else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for nome in nomes:
        if os.path.exists(nome):
            return ImageFont.truetype(nome, tamanho)
    return ImageFont.load_default()


def logo():
    fundo, principal, secundaria, acento, tinta = CORES
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" role="img">
<title>ARA 830 Ilustração Editorial</title>
<rect x="8" y="8" width="224" height="224" rx="18" fill="{fundo}" stroke="{tinta}" stroke-width="4"/>
<circle cx="168" cy="62" r="26" fill="{acento}" stroke="{tinta}" stroke-width="4"/>
<path d="M28 150 Q60 128 92 150 T156 150 T220 150" fill="none" stroke="{tinta}" stroke-width="6" stroke-linecap="round"/>
<path d="M28 182 Q60 160 92 182 T156 182 T220 182" fill="none" stroke="{secundaria}" stroke-width="6" stroke-linecap="round"/>
<polygon points="70,138 170,138 148,162 92,162" fill="{principal}" stroke="{tinta}" stroke-width="4"/>
<line x1="120" y1="138" x2="120" y2="52" stroke="{tinta}" stroke-width="5"/>
<polygon points="120,52 120,132 168,132" fill="{acento}" stroke="{tinta}" stroke-width="4"/>
<polygon points="120,68 120,132 84,132" fill="{fundo}" stroke="{tinta}" stroke-width="4"/>
</svg>
'''
    with open(os.path.join(RAIZ, "assets", "logo.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def cena(largura, altura, progresso=1.0):
    """Prancheta inclinada: revista em colunas, vegetal, potes, réguas, fita."""
    img = Image.new("RGB", (largura, altura), "#755636")
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, largura, 150):  # tábuas da mesa
        d.line([(x, 0), (x - 40, altura)], fill="#654a2c", width=4)
    # prancheta
    margem = 46
    d.rounded_rectangle([margem, 30, largura - margem, altura - 30], 14,
                        fill="#c9a877", outline="#8a6a42", width=4)
    # régua superior com marcações
    d.rectangle([margem + 26, 46, largura - margem - 26, 74],
                fill="#e7d6ae", outline="#a98d5c")
    for x in range(margem + 36, largura - margem - 30, 16):
        alto = 16 if (x // 16) % 5 == 0 else 9
        d.line([(x, 46), (x, 46 + alto)], fill="#8a6f45", width=2)
    # presilha
    cx = largura // 2
    d.rounded_rectangle([cx - 95, 12, cx + 95, 46], 8, fill="#9aa0a3",
                        outline="#6f7477", width=3)
    d.rounded_rectangle([cx - 36, 20, cx + 36, 34], 7, fill="#7d8387")
    # página da revista
    px0, py0 = margem + 44, 96
    px1, py1 = largura - margem - 300, altura - 66
    d.rectangle([px0 + 6, py0 + 8, px1 + 6, py1 + 8], fill=(60, 40, 15, 90))
    d.rectangle([px0, py0, px1, py1], fill="#f7f1df")
    for (fx, fy, ang) in [(px0 - 8, py0 - 8, -35), (px1 - 70, py0 - 8, 35),
                          (px0 - 8, py1 - 18, 35), (px1 - 70, py1 - 18, -35)]:
        d.polygon([(fx, fy), (fx + 78, fy + 10), (fx + 72, fy + 32),
                   (fx - 4, fy + 22)], fill=(232, 214, 150, 200))
    d.text((px0 + 26, py0 + 18), "Ilustração Editorial",
           font=fonte(30, True), fill="#2b2118")
    d.text((px1 - 140, py0 + 28), "ARA 830 · prova 1",
           font=fonte(15), fill="#6b5636")
    d.line([(px0 + 26, py0 + 62), (px1 - 26, py0 + 62)], fill="#2b2118", width=3)
    # colunas de texto (linhas)
    meio = (px0 + px1) // 2
    for coluna_x in (px0 + 26, meio + 14):
        for i in range(7):
            y = py0 + 82 + i * 17
            fim = (meio - 14) if coluna_x < meio else (px1 - 26)
            d.line([(coluna_x, y), (fim - (i % 3) * 22, y)],
                   fill="#9a8a68", width=5)
    d.line([(meio, py0 + 78), (meio, py0 + 196)], fill="#d8c9a3", width=2)
    # papel vegetal com a ilustração (mar da demo)
    vx0, vy0, vx1, vy1 = px0 + 26, py0 + 222, px1 - 26, py1 - 52
    deslize = int((1 - progresso) * 46)
    d.rectangle([vx0, vy0 + deslize, vx1, vy1 + deslize],
                fill=(252, 250, 240, 225), outline="#a0916e", width=2)
    fundo, principal, secundaria, acento, tinta = CORES
    ix0, iy0, ix1, iy1 = vx0 + 16, vy0 + 16 + deslize, vx1 - 16, vy1 - 16 + deslize
    d.rectangle([ix0, iy0, ix1, iy1], fill=fundo, outline=tinta, width=2)
    sol_r = 34
    d.ellipse([ix1 - 130, iy0 + 22, ix1 - 130 + sol_r * 2, iy0 + 22 + sol_r * 2],
              fill=acento, outline=tinta, width=3)
    horizonte = iy0 + int((iy1 - iy0) * 0.55)
    for onda_i in range(4):
        y_base = horizonte + onda_i * 30
        pontos = []
        total = 60
        limite = int(total * progresso)
        for i in range(limite + 1):
            x = ix0 + (ix1 - ix0) * i / total
            y = y_base + 8 * math.sin(i * 0.55 + onda_i)
            pontos.append((x, y))
        if len(pontos) > 1:
            d.line(pontos, fill=tinta, width=4)
    bx = ix0 + int((ix1 - ix0) * 0.42)
    by = horizonte - 6
    d.polygon([(bx - 78, by), (bx + 78, by), (bx + 48, by + 34), (bx - 48, by + 34)],
              fill=principal, outline=tinta, width=3)
    d.line([(bx, by), (bx, by - 128)], fill=tinta, width=4)
    d.polygon([(bx, by - 128), (bx, by - 6), (bx + 66, by - 6)],
              fill=acento, outline=tinta, width=3)
    d.polygon([(bx, by - 112), (bx, by - 6), (bx - 50, by - 6)],
              fill="#f7f1df", outline=tinta, width=3)
    d.text((px0 + 26, py1 - 40), DEMO["alt_text"][:86] + "…",
           font=fonte(14), fill="#5c4a30")
    # margem: anotações a lápis + potes de tinta
    mx = px1 + 34
    d.text((mx, py0 + 4), "anotações", font=fonte(21, True), fill="#3d4a6b")
    chaves = ", ".join(c["palavra"] for c in DEMO["palavras_chave"][:3])
    linhas = [f"tema: {DEMO['tema']}", f"chaves: {chaves}",
              f"estilo: {DEMO['estilo']}", f"formato: {DEMO['formato']}",
              f"contraste {DEMO['contraste_tinta_fundo']}:1"]
    for i, linha in enumerate(linhas):
        d.text((mx, py0 + 46 + i * 30), linha, font=fonte(16), fill="#3d4a6b")
    potes = [("nanquim", "#1c1c22"), ("colagem", "#b35c33"),
             ("aquarela", "#7fa8b8"), ("xilo", "#4a3220")]
    for i, (nome, cor) in enumerate(potes):
        x = mx + (i % 2) * 118
        y = py0 + 226 + (i // 2) * 108
        d.rounded_rectangle([x, y, x + 76, y + 64], 10, fill=cor,
                            outline="#2b2118", width=3)
        d.rectangle([x + 12, y - 12, x + 64, y], fill="#2b2118")
        if nome == DEMO["estilo"]:
            d.rounded_rectangle([x - 6, y - 18, x + 82, y + 70], 12,
                                outline="#b35c33", width=4)
        d.text((x + 4, y + 70), nome, font=fonte(15), fill="#3d4a6b")
    d.rounded_rectangle([mx, py1 - 64, mx + 228, py1 - 14], 6,
                        fill="#8c4a2f", outline="#6e3822", width=3)
    d.text((mx + 34, py1 - 52), "ilustrar a matéria",
           font=fonte(19, True), fill="#f7f1df")
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    logo()
    cena(1240, 820, 1.0).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(930, 615, p / 11) for p in range(12)]
    quadros += [quadros[-1]] * 4
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("assets gerados: logo.svg, print.png, demo.gif")


if __name__ == "__main__":
    main()
