"""Núcleo do ARA 830: texto → palavras-chave → tema → ilustração SVG.

Tudo determinístico: a semente nasce do próprio texto (SHA-256), então o
mesmo título+texto+estilo+formato sempre gera o mesmo SVG, byte a byte.
Só biblioteca padrão, zero rede.
"""
import hashlib
import math
import random
import re
import unicodedata
from collections import Counter
from xml.sax.saxutils import escape


class ErroIlustracao(ValueError):
    pass


STOPWORDS = set("""
a ao aos as ate com como da das de do dos e ela ele em entre era essa esse
esta este eu foi ha isso ja lhe mais mas meu minha muito na nao nas no nos
num numa o os ou para pela pelo pelas pelos por qual quando que quem se sem
ser seu sua sao tambem te tem ter um uma uns umas sobre apos antes durante
onde porque pois assim ainda apenas cada todo toda todos todas outro outra
mesmo mesma lhe lhes nos vos me ti si consigo
""".split())

# Léxicos por tema (formas já normalizadas, sem acento).
TEMAS = {
    "mar": "mar oceano onda ondas praia barco vela veleiro porto pescador rede "
           "mare areia farol navio ancora sal espuma horizonte ilha costa "
           "mergulho concha gaivota".split(),
    "cidade": "cidade rua avenida predio predios janela janelas praca bairro "
              "onibus metro esquina calcada farol transito ponte telhado "
              "mercado feira multidao asfalto poste vitrine".split(),
    "natureza": "floresta arvore arvores folha folhas rio mata jardim flor "
                "flores passaros passaro chuva terra semente raiz campo "
                "verde bosque cachoeira lago montanha".split(),
    "tecnologia": "computador codigo dados rede digital tela teclado robo "
                  "maquina circuito chip algoritmo software internet "
                  "servidor sensor automacao programa sistema eletronico".split(),
    "memoria": "memoria lembranca lembrancas infancia foto fotos album "
               "relogio tempo passado avo casa antiga carta cartas saudade "
               "historia geracao arquivo retrato".split(),
    "viagem": "viagem estrada caminho mapa trem aviao mala destino trilha "
              "montanhas montanha vale deserto fronteira rota passageiro "
              "bagagem aeroporto estacao horizonte".split(),
}

ROTULOS_TEMA = {
    "mar": "o mar", "cidade": "a cidade", "natureza": "a natureza",
    "tecnologia": "a tecnologia", "memoria": "a memória",
    "viagem": "a viagem", "abstrato": "formas abstratas",
}

# Paleta por tema: [fundo, principal, secundaria, acento, tinta]
PALETAS = {
    "mar": ["#eef3ec", "#1d5c6e", "#3e92a3", "#e8a13a", "#12333d"],
    "cidade": ["#f2ead9", "#8c4a2f", "#c98a4b", "#33526b", "#2b2118"],
    "natureza": ["#eef0dd", "#2e6b34", "#7fae4c", "#e3b23c", "#1c3a20"],
    "tecnologia": ["#e8ece7", "#274156", "#3f7d8c", "#d96f32", "#141f28"],
    "memoria": ["#f4ead8", "#8a6d4b", "#c2a06b", "#9c4a3c", "#3a2c1e"],
    "viagem": ["#f3ecdc", "#b35c33", "#d99a4e", "#4a6b7c", "#33241a"],
    "abstrato": ["#f1ede2", "#5b5f97", "#9a8fb0", "#d98e4a", "#26243a"],
}
NOMES_COR = ["fundo", "principal", "secundária", "acento", "tinta"]

FORMATOS = {
    "revista": (600, 800),
    "site": (960, 540),
    "quadrado": (720, 720),
}

# Cada estilo muda de verdade traço, hachura, opacidade e tratamento da cor.
ESTILOS = {
    "nanquim": {"traco": 3.2, "opacidade": 0.92, "hachura": 9, "dash": "",
                "preenchimento": 0.16, "mono": True, "rotulo": "nanquim"},
    "colagem": {"traco": 1.2, "opacidade": 1.0, "hachura": 0, "dash": "",
                "preenchimento": 0.95, "mono": False, "rotulo": "colagem"},
    "aquarela": {"traco": 1.6, "opacidade": 0.55, "hachura": 0, "dash": "",
                 "preenchimento": 0.42, "mono": False, "rotulo": "aquarela"},
    "xilogravura": {"traco": 4.6, "opacidade": 1.0, "hachura": 6,
                    "dash": "7 4", "preenchimento": 0.85, "mono": True,
                    "rotulo": "xilogravura"},
}

TEXTO_DEMO = {
    "titulo": "O farol que acordava a vila",
    "texto": ("Antes do sol nascer, o pescador empurrava o barco pela areia "
              "e olhava o mar. As ondas batiam no porto, a gaivota riscava "
              "o horizonte e a vela branca recolhia o vento da manhã. "
              "O farol apagava devagar, a maré subia na praia e o barco "
              "voltava com rede cheia de peixe e sal na camisa. Quem mora "
              "perto do mar aprende o relógio das ondas: cada onda conta "
              "uma história do oceano, cada barco guarda o cheiro da costa."),
    "estilo": "nanquim",
    "formato": "revista",
}


def normalizar(palavra):
    """Minúsculas e sem acentos: 'Memória' → 'memoria'."""
    decomposta = unicodedata.normalize("NFKD", palavra.lower())
    return "".join(c for c in decomposta if not unicodedata.combining(c))


def tokenizar(texto):
    return [normalizar(p) for p in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", texto or "")]


def palavras_chave(titulo, texto, limite=8):
    """Frequência ponderada: palavra do título vale o dobro."""
    contagem = Counter()
    for palavra in tokenizar(texto):
        if len(palavra) >= 3 and palavra not in STOPWORDS:
            contagem[palavra] += 1
    for palavra in tokenizar(titulo):
        if len(palavra) >= 3 and palavra not in STOPWORDS:
            contagem[palavra] += 2
    ordenadas = sorted(contagem.items(), key=lambda kv: (-kv[1], kv[0]))
    total = sum(contagem.values()) or 1
    return [{"palavra": p, "ocorrencias": n, "peso": round(n / total, 4)}
            for p, n in ordenadas[:limite]]


def detectar_tema(titulo, texto):
    """Pontua cada léxico; empate resolve pela ordem fixa de TEMAS."""
    tokens = Counter(tokenizar(titulo) * 2 + tokenizar(texto))
    pontuacoes = {tema: sum(tokens.get(p, 0) for p in lex)
                  for tema, lex in TEMAS.items()}
    melhor = max(TEMAS, key=lambda t: pontuacoes[t])
    if pontuacoes[melhor] == 0:
        melhor = "abstrato"
    return melhor, pontuacoes


def paleta(tema, estilo):
    cores = list(PALETAS[tema])
    if ESTILOS[estilo]["mono"]:
        # nanquim/xilogravura: quase monocromático, acento preservado.
        cores[1] = cores[4]
        cores[2] = cores[4]
    return [{"nome": n, "hex": c} for n, c in zip(NOMES_COR, cores)]


def _luminancia(hexcor):
    canais = [int(hexcor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    canais = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
              for c in canais]
    return 0.2126 * canais[0] + 0.7152 * canais[1] + 0.0722 * canais[2]


def contraste(hex_a, hex_b):
    """Razão de contraste WCAG entre duas cores."""
    la, lb = _luminancia(hex_a), _luminancia(hex_b)
    maior, menor = max(la, lb), min(la, lb)
    return round((maior + 0.05) / (menor + 0.05), 2)


def alt_text(titulo, tema, estilo, chaves):
    palavras = ", ".join(c["palavra"] for c in chaves[:3]) or "sem palavras-chave"
    return (f"Ilustração editorial em {ESTILOS[estilo]['rotulo']} sobre "
            f"{ROTULOS_TEMA[tema]}, inspirada em “{titulo}” "
            f"(palavras-chave: {palavras}).")


def _semente(titulo, texto, estilo, formato, variante):
    bruto = f"{titulo}\n{texto}\n{estilo}\n{formato}\n{variante}".encode("utf-8")
    return int(hashlib.sha256(bruto).hexdigest()[:12], 16)


def _f(v):
    return f"{v:.1f}"


class _Tela:
    """Acumula elementos SVG com o tratamento do estilo aplicado."""

    def __init__(self, largura, altura, cores, estilo, rng):
        self.w, self.h = largura, altura
        self.c = cores  # fundo, principal, secundaria, acento, tinta
        self.e = ESTILOS[estilo]
        self.rng = rng
        self.partes = []

    def _attrs(self, cor, preencher=True):
        dash = f' stroke-dasharray="{self.e["dash"]}"' if self.e["dash"] else ""
        fill = cor if preencher else "none"
        return (f'fill="{fill}" fill-opacity="{self.e["preenchimento"]}" '
                f'stroke="{self.c[4]}" stroke-width="{self.e["traco"]}" '
                f'opacity="{self.e["opacidade"]}"{dash}')

    def circulo(self, cx, cy, r, cor, preencher=True):
        self.partes.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r)}" '
                           f'{self._attrs(cor, preencher)}/>')

    def retangulo(self, x, y, w, h, cor):
        self.partes.append(f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" '
                           f'height="{_f(h)}" {self._attrs(cor)}/>')

    def poligono(self, pontos, cor):
        pts = " ".join(f"{_f(x)},{_f(y)}" for x, y in pontos)
        self.partes.append(f'<polygon points="{pts}" {self._attrs(cor)}/>')

    def caminho(self, d, cor=None, largura_extra=0):
        cor = cor or self.c[4]
        dash = f' stroke-dasharray="{self.e["dash"]}"' if self.e["dash"] else ""
        self.partes.append(
            f'<path d="{d}" fill="none" stroke="{cor}" '
            f'stroke-width="{self.e["traco"] + largura_extra}" '
            f'stroke-linecap="round" opacity="{self.e["opacidade"]}"{dash}/>')

    def onda(self, y, amplitude, cor):
        pontos = []
        for i in range(25):
            x = self.w * i / 24
            yy = y + amplitude * math.sin(i * 1.35 + y * 0.05)
            pontos.append((x, yy))
        d = "M" + " L".join(f"{_f(x)} {_f(yy)}" for x, yy in pontos)
        self.caminho(d, cor)

    def hachura(self, x, y, w, h):
        passo = self.e["hachura"]
        if not passo:
            return
        for i in range(int(w // passo) + 1):
            x0 = x + i * passo
            self.caminho(f"M{_f(x0)} {_f(y + h)} L{_f(x0 + h * 0.5)} {_f(y)}",
                         self.c[4], largura_extra=-1.6)

    def graos(self, n=90):
        for _ in range(n):
            x, y = self.rng.uniform(0, self.w), self.rng.uniform(0, self.h)
            r = self.rng.uniform(0.8, 2.2)
            self.partes.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r)}" '
                               f'fill="{self.c[4]}" opacity="0.18"/>')


def _desenhar(tela, tema, variante):
    w, h, rng, c = tela.w, tela.h, tela.rng, tela.c
    # Composição: a variante move horizonte, foco e escala do motivo.
    horizonte = h * (0.52 + 0.12 * variante)
    foco_x = w * (0.34 + 0.16 * variante)
    escala = 0.85 + 0.18 * variante
    tela.circulo(foco_x + w * 0.22, h * 0.20, min(w, h) * 0.11 * escala, c[3])

    if tema == "mar":
        for i in range(6):
            tela.onda(horizonte + i * h * 0.075, 10 + i * 3,
                      c[1] if i % 2 else c[2])
        bx, by = foco_x, horizonte - h * 0.02
        tela.poligono([(bx - 90 * escala, by), (bx + 90 * escala, by),
                       (bx + 55 * escala, by + 42 * escala),
                       (bx - 55 * escala, by + 42 * escala)], c[1])
        tela.caminho(f"M{_f(bx)} {_f(by)} L{_f(bx)} {_f(by - 150 * escala)}")
        tela.poligono([(bx, by - 150 * escala), (bx, by - 8),
                       (bx + 78 * escala, by - 8)], c[3])
        tela.poligono([(bx, by - 132 * escala), (bx, by - 8),
                       (bx - 58 * escala, by - 8)], c[2])
        for i in range(3):  # gaivotas
            gx, gy = rng.uniform(w * 0.1, w * 0.9), rng.uniform(h * 0.08, h * 0.3)
            tela.caminho(f"M{_f(gx - 16)} {_f(gy)} Q{_f(gx)} {_f(gy - 12)} "
                         f"{_f(gx + 16)} {_f(gy)}")
    elif tema == "cidade":
        x = w * 0.04
        while x < w * 0.94:
            bw = rng.uniform(w * 0.09, w * 0.16)
            bh = rng.uniform(h * 0.28, h * 0.62) * escala
            tela.retangulo(x, horizonte + h * 0.18 - bh, bw, bh,
                           c[1] if rng.random() < 0.5 else c[2])
            for fy in range(int(bh // 46)):
                for fx in range(int(bw // 34)):
                    if rng.random() < 0.62:
                        tela.retangulo(x + 10 + fx * 34,
                                       horizonte + h * 0.18 - bh + 14 + fy * 46,
                                       16, 22, c[3])
            x += bw + w * 0.015
        tela.caminho(f"M0 {_f(horizonte + h * 0.18)} L{_f(w)} "
                     f"{_f(horizonte + h * 0.18)}", c[4], 2)
        tela.hachura(w * 0.05, horizonte + h * 0.24, w * 0.9, h * 0.1)
    elif tema == "natureza":
        tela.poligono([(0, horizonte + h * 0.3), (w * 0.4, horizonte - h * 0.05),
                       (w * 0.75, horizonte + h * 0.3), (w, horizonte + h * 0.1),
                       (w, h), (0, h)], c[2])
        for i in range(7):
            tx = w * (0.08 + 0.13 * i) + rng.uniform(-14, 14)
            ty = horizonte + h * rng.uniform(0.05, 0.28)
            th = h * rng.uniform(0.16, 0.3) * escala
            tela.caminho(f"M{_f(tx)} {_f(ty)} L{_f(tx)} {_f(ty - th * 0.45)}",
                         c[4], 2)
            tela.circulo(tx, ty - th * 0.72, th * 0.34, c[1])
            tela.circulo(tx - th * 0.22, ty - th * 0.52, th * 0.22, c[2])
        tela.onda(h * 0.92, 7, c[1])
    elif tema == "tecnologia":
        nos = [(rng.uniform(w * 0.08, w * 0.92), rng.uniform(h * 0.1, h * 0.85))
               for _ in range(14)]
        for i, (x1, y1) in enumerate(nos):
            x2, y2 = nos[(i + 3) % len(nos)]
            tela.caminho(f"M{_f(x1)} {_f(y1)} L{_f(x2)} {_f(y1)} "
                         f"L{_f(x2)} {_f(y2)}", c[2])
        for x, y in nos:
            tela.circulo(x, y, rng.uniform(7, 15) * escala, c[3])
        tela.retangulo(foco_x - 80 * escala, h * 0.36, 160 * escala,
                       120 * escala, c[1])
        for i in range(5):
            tela.caminho(f"M{_f(foco_x - 80 * escala)} "
                         f"{_f(h * 0.36 + 18 + i * 22)} "
                         f"L{_f(foco_x - 118 * escala)} "
                         f"{_f(h * 0.36 + 18 + i * 22)}", c[4])
    elif tema == "memoria":
        cx, cy, r = foco_x, h * 0.42, min(w, h) * 0.26 * escala
        tela.circulo(cx, cy, r, c[2], preencher=False)
        tela.circulo(cx, cy, r * 0.94, c[1], preencher=False)
        for i in range(12):
            ang = i * math.pi / 6
            tela.caminho(f"M{_f(cx + r * 0.82 * math.cos(ang))} "
                         f"{_f(cy + r * 0.82 * math.sin(ang))} "
                         f"L{_f(cx + r * 0.92 * math.cos(ang))} "
                         f"{_f(cy + r * 0.92 * math.sin(ang))}")
        tela.caminho(f"M{_f(cx)} {_f(cy)} L{_f(cx + r * 0.45)} {_f(cy - r * 0.4)}",
                     c[4], 2)
        tela.caminho(f"M{_f(cx)} {_f(cy)} L{_f(cx - r * 0.2)} {_f(cy - r * 0.72)}",
                     c[3], 2)
        for i in range(3):  # fotos penduradas
            fx = w * (0.12 + 0.3 * i)
            fy = h * (0.74 + 0.04 * (i % 2))
            tela.retangulo(fx, fy, w * 0.17, h * 0.15, c[3] if i == 1 else c[1])
            tela.retangulo(fx + 8, fy + 8, w * 0.17 - 16, h * 0.15 - 28, c[0])
    elif tema == "viagem":
        tela.poligono([(0, horizonte), (w * 0.3, horizonte - h * 0.34 * escala),
                       (w * 0.55, horizonte), (w * 0.78, horizonte - h * 0.26),
                       (w, horizonte), (w, h), (0, h)], c[2])
        tela.poligono([(w * 0.24, horizonte - h * 0.24 * escala),
                       (w * 0.3, horizonte - h * 0.34 * escala),
                       (w * 0.36, horizonte - h * 0.24 * escala)], c[0])
        tela.poligono([(foco_x - w * 0.05, h), (foco_x + w * 0.05, h),
                       (foco_x + w * 0.012, horizonte), (foco_x - w * 0.012, horizonte)],
                      c[1])
        for i in range(5):
            yy = horizonte + (h - horizonte) * (i + 0.5) / 5
            tela.caminho(f"M{_f(foco_x)} {_f(yy - 12)} L{_f(foco_x)} {_f(yy + 12)}",
                         c[0], 1)
        tela.caminho(f"M{_f(w * 0.08)} {_f(h * 0.16)} Q{_f(w * 0.5)} "
                     f"{_f(h * 0.02)} {_f(w * 0.9)} {_f(h * 0.2)}", c[3], 1)
    else:  # abstrato
        for i in range(9):
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            r = rng.uniform(min(w, h) * 0.05, min(w, h) * 0.2) * escala
            if i % 3 == 0:
                tela.circulo(x, y, r, [c[1], c[2], c[3]][i % 3])
            elif i % 3 == 1:
                tela.poligono([(x, y - r), (x + r, y + r), (x - r, y + r)],
                              [c[1], c[2], c[3]][i % 3])
            else:
                tela.onda(y, r * 0.25, [c[1], c[2], c[3]][i % 3])
    tela.hachura(w * 0.04, h * 0.86, w * 0.3, h * 0.08)
    tela.graos()


def gerar_svg(titulo, texto, estilo, formato, variante=0):
    largura, altura = FORMATOS[formato]
    tema, _ = detectar_tema(titulo, texto)
    cores = [p["hex"] for p in paleta(tema, estilo)]
    rng = random.Random(_semente(titulo, texto, estilo, formato, variante))
    tela = _Tela(largura, altura, cores, estilo, rng)
    _desenhar(tela, tema, variante)
    titulo_svg = escape(titulo or "Ilustração editorial")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" '
        f'width="{largura}" height="{altura}" role="img">'
        f"<title>{titulo_svg}</title>"
        f'<rect width="{largura}" height="{altura}" fill="{cores[0]}"/>'
        + "".join(tela.partes)
        + f'<rect x="10" y="10" width="{largura - 20}" height="{altura - 20}" '
          f'fill="none" stroke="{cores[4]}" stroke-width="2" opacity="0.55"/>'
        "</svg>\n")


def validar(dados):
    if not isinstance(dados, dict):
        raise ErroIlustracao("o corpo precisa ser um objeto JSON")
    titulo = str(dados.get("titulo") or "").strip()
    texto = str(dados.get("texto") or "").strip()
    estilo = str(dados.get("estilo") or "nanquim").strip().lower()
    formato = str(dados.get("formato") or "revista").strip().lower()
    if not titulo:
        raise ErroIlustracao("informe o título do texto")
    if len(texto.split()) < 8:
        raise ErroIlustracao("o texto precisa de pelo menos 8 palavras")
    if len(texto) > 20000:
        raise ErroIlustracao("texto longo demais (máximo 20000 caracteres)")
    if estilo not in ESTILOS:
        raise ErroIlustracao("estilo deve ser nanquim, colagem, aquarela "
                             "ou xilogravura")
    if formato not in FORMATOS:
        raise ErroIlustracao("formato deve ser revista, site ou quadrado")
    return titulo, texto, estilo, formato


def ilustrar(dados):
    titulo, texto, estilo, formato = validar(dados)
    chaves = palavras_chave(titulo, texto)
    tema, pontuacoes = detectar_tema(titulo, texto)
    cores = paleta(tema, estilo)
    largura, altura = FORMATOS[formato]
    nomes_variantes = ["composição A — horizonte baixo",
                       "composição B — foco central",
                       "composição C — motivo ampliado"]
    variantes = [{"nome": nomes_variantes[v], "variante": v,
                  "svg": gerar_svg(titulo, texto, estilo, formato, v)}
                 for v in range(3)]
    return {
        "titulo": titulo, "estilo": estilo, "formato": formato,
        "dimensoes": {"largura": largura, "altura": altura},
        "tema": tema, "pontuacoes_tema": pontuacoes,
        "palavras_chave": chaves, "paleta": cores,
        "contraste_tinta_fundo": contraste(cores[4]["hex"], cores[0]["hex"]),
        "alt_text": alt_text(titulo, tema, estilo, chaves),
        "svg": variantes[0]["svg"], "variantes": variantes,
    }


def demo():
    resultado = ilustrar(dict(TEXTO_DEMO))
    resultado["entrada"] = dict(TEXTO_DEMO)
    return resultado


def grafico_svg():
    """Barras das palavras-chave da demo + amostras da paleta (determinístico)."""
    d = demo()
    chaves = d["palavras_chave"]
    cores = [p["hex"] for p in d["paleta"]]
    largura, altura = 860, 120 + 44 * len(chaves) + 110
    maximo = max(c["ocorrencias"] for c in chaves) or 1
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} '
              f'{altura}" width="{largura}" height="{altura}" role="img">',
              f"<title>Palavras-chave e paleta — {escape(d['titulo'])}</title>",
              f'<rect width="{largura}" height="{altura}" fill="{cores[0]}"/>',
              f'<text x="36" y="48" font-family="Georgia,serif" font-size="26" '
              f'fill="{cores[4]}">Palavras-chave da demo · tema {d["tema"]}</text>']
    for i, chave in enumerate(chaves):
        y = 78 + i * 44
        bw = 520 * chave["ocorrencias"] / maximo
        partes.append(f'<text x="36" y="{y + 20}" font-family="Georgia,serif" '
                      f'font-size="19" fill="{cores[4]}">'
                      f'{escape(chave["palavra"])}</text>')
        partes.append(f'<rect x="220" y="{y}" width="{bw:.1f}" height="26" '
                      f'fill="{cores[1 + i % 3]}" stroke="{cores[4]}" '
                      f'stroke-width="1.5"/>')
        partes.append(f'<text x="{232 + bw:.1f}" y="{y + 20}" '
                      f'font-family="Georgia,serif" font-size="18" '
                      f'fill="{cores[4]}">{chave["ocorrencias"]}</text>')
    y0 = 96 + 44 * len(chaves)
    partes.append(f'<text x="36" y="{y0}" font-family="Georgia,serif" '
                  f'font-size="20" fill="{cores[4]}">Paleta ({d["estilo"]}) · '
                  f'contraste tinta/fundo {d["contraste_tinta_fundo"]}:1</text>')
    for i, cor in enumerate(d["paleta"]):
        x = 36 + i * 158
        partes.append(f'<rect x="{x}" y="{y0 + 16}" width="140" height="52" '
                      f'fill="{cor["hex"]}" stroke="{cores[4]}" stroke-width="1.5"/>')
        partes.append(f'<text x="{x}" y="{y0 + 90}" font-family="Georgia,serif" '
                      f'font-size="16" fill="{cores[4]}">{cor["nome"]} '
                      f'{cor["hex"]}</text>')
    partes.append("</svg>\n")
    return "".join(partes)
