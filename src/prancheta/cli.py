import argparse
import json
import os
import sys

from . import __version__, core
from .server import servir


def _resumo(d):
    chaves = ", ".join(f"{c['palavra']} ({c['ocorrencias']})"
                       for c in d["palavras_chave"])
    paleta = " · ".join(f"{c['nome']} {c['hex']}" for c in d["paleta"])
    print(f"ARA 830 · Ilustração Editorial — “{d['titulo']}”")
    print(f"  tema {d['tema']} · estilo {d['estilo']} · formato {d['formato']} "
          f"({d['dimensoes']['largura']}×{d['dimensoes']['altura']})")
    print(f"  palavras-chave: {chaves}")
    print(f"  paleta: {paleta}")
    print(f"  contraste tinta/fundo: {d['contraste_tinta_fundo']}:1")
    print(f"  alt-text: {d['alt_text']}")
    print(f"  variantes: {len(d['variantes'])} composições "
          f"({', '.join(v['nome'] for v in d['variantes'])})")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara830",
        description="ARA 830 Ilustração Editorial — ilustrações procedurais "
                    "para textos, revistas e sites, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ARA 830 Ilustração Editorial {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="SVG de palavras-chave e paleta da demo")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="prancheta em 127.0.0.1:8300")
    s.add_argument("--porta", type=int, default=8300)
    il = sub.add_parser("ilustrar", help="ilustra um JSON {titulo,texto,estilo,formato}")
    il.add_argument("entrada")
    il.add_argument("--saida", default="ilustracao.svg")
    il.add_argument("--json", action="store_true",
                    help="imprime o resultado completo em JSON")
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            _resumo(core.demo())
        elif args.comando == "grafico":
            pasta = os.path.dirname(os.path.abspath(args.arquivo))
            os.makedirs(pasta, exist_ok=True)
            with open(args.arquivo, "w", encoding="utf-8") as f:
                f.write(core.grafico_svg())
            print(f"gráfico escrito em {args.arquivo}")
        elif args.comando == "serve":
            servir(args.porta)
        elif args.comando == "ilustrar":
            with open(args.entrada, encoding="utf-8") as f:
                dados = json.load(f)
            resultado = core.ilustrar(dados)
            with open(args.saida, "w", encoding="utf-8") as f:
                f.write(resultado["svg"])
            if args.json:
                print(json.dumps(resultado, ensure_ascii=False, indent=2))
            else:
                _resumo(resultado)
                print(f"  ilustração escrita em {args.saida}")
    except (core.ErroIlustracao, OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
