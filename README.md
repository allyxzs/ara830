# ARA 830 · Ilustração Editorial

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="120" alt="Logo do ARA 830: veleiro em nanquim sobre ondas">

> **O texto vira imagem, na sua prancheta.** Cole a matéria, escolha o pote
> de tinta e receba a ilustração — sem nuvem, sem conta, sem sair da máquina.

O ARA 830 lê título e texto, extrai as palavras-chave, detecta o tema,
escolhe paleta e composição e desenha uma **ilustração SVG procedural
determinística**: a semente nasce do próprio texto (SHA-256), então a mesma
matéria gera sempre a mesma prova, byte a byte. Feito para revistas, sites e
qualquer texto que mereça uma imagem com estilo próprio.

## O que ele faz

- **Palavras-chave** por frequência, com stopwords pt-BR removidas, acentos
  normalizados e palavras do título pesando o dobro.
- **Tema detectado por léxicos**: mar, cidade, natureza, tecnologia, memória
  e viagem (sem acerto, cai em formas abstratas) — cada tema desenha suas
  formas: ondas e veleiro, prédios e janelas, árvores e sol, circuitos,
  relógio e fotos, estrada e montanhas.
- **4 estilos de verdade**: nanquim (traço fino, hachura, quase
  monocromático), colagem (preenchimento cheio), aquarela (opacidade baixa,
  cor lavada) e xilogravura (traço grosso tracejado, hachura densa).
- **3 variantes de composição** (horizonte baixo, foco central, motivo
  ampliado) e **3 formatos**: revista (retrato 600×800), site (paisagem
  960×540) e quadrado (720×720).
- **Paleta por tema** com contraste WCAG tinta/fundo calculado e
  **alt-text sugerido em pt-BR** para acessibilidade.
- **Prancheta de ilustrador** no navegador local: página de revista em
  colunas sob papel vegetal translúcido, potes de tinta clicáveis para
  trocar o estilo, réguas com marcações, fita adesiva nos cantos e controles
  como anotações a lápis na margem.

## Demo (saída real, conferida)

```console
$ ./bin/ara830 demo
ARA 830 · Ilustração Editorial — “O farol que acordava a vila”
  tema mar · estilo nanquim · formato revista (600×800)
  palavras-chave: barco (3), farol (3), acordava (2), mar (2), ondas (2), vila (2), apagava (1), aprende (1)
  paleta: fundo #eef3ec · principal #12333d · secundária #12333d · acento #e8a13a · tinta #12333d
  contraste tinta/fundo: 11.92:1
  alt-text: Ilustração editorial em nanquim sobre o mar, inspirada em “O farol que acordava a vila” (palavras-chave: barco, farol, acordava).
  variantes: 3 composições (composição A — horizonte baixo, composição B — foco central, composição C — motivo ampliado)
```

![print da prancheta](assets/print.png)

![gráfico de palavras-chave e paleta](assets/grafico.svg)

## Como rodar

Só Python 3.12+ (biblioteca padrão, zero dependências):

```bash
./bin/ara830 demo                                   # demonstração offline
./bin/ara830 ilustrar exemplo/texto-demo.json       # gera ilustracao.svg
./bin/ara830 ilustrar exemplo/texto-demo.json --saida capa.svg --json
./bin/ara830 grafico assets/grafico.svg             # barras + paleta da demo
./bin/ara830 serve                                  # prancheta em 127.0.0.1:8300
./bin/ara830 --version
```

O arquivo de entrada do `ilustrar` é um JSON simples:

```json
{"titulo": "O farol que acordava a vila", "texto": "Antes do sol nascer…",
 "estilo": "nanquim", "formato": "revista"}
```

`estilo`: `nanquim` · `colagem` · `aquarela` · `xilogravura`.
`formato`: `revista` · `site` · `quadrado`.

## API local

Servidor só em `127.0.0.1:8300`, sem rede externa:

| Rota | Resposta |
| --- | --- |
| `GET /` | a prancheta (HTML inline, sem CDN) |
| `GET /api/health` | `{"ok": true, "agente": "ara830", "porta": 8300}` |
| `GET /api/demo` | resultado completo da demo |
| `POST /api/ilustrar` | `{titulo, texto, estilo, formato}` → palavras-chave, tema, paleta, contraste, alt-text, `svg` e 3 `variantes` |

Erros de validação retornam `400` com `{"erro": "..."}`; o corpo é limitado
a 64 KiB.

## Testes

```bash
make test    # unittest: núcleo, estilos, formatos, demo/grafico, servidor
make check   # testes + grafico em /tmp com diff byte a byte
make assets  # regenera logo/print/gif (requer Pillow, só para os assets)
```

## Privacidade

Tudo roda na sua máquina: o texto nunca sai dela, não há telemetria, conta
nem chamada de rede. O servidor escuta apenas em `127.0.0.1`.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
