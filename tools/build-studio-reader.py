#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Põe o leitor de multifónicos dentro do Archive Studio.

O motor vive em analyser/reader.js e é o mesmo que a página /analyser/ do site
usa. A janela que o Studio abre é analyser/studio-reader.html, que traz o motor
colado lá dentro (não pode ir buscá-lo a um ficheiro ao lado, porque corre
dentro do Studio e não num servidor).

Corre isto sempre que mexeres em analyser/reader.js ou em
analyser/studio-reader.html:

    python3 tools/build-studio-reader.py

Depois é só abrir o Studio e Publicar como de costume.
"""

import base64
import gzip
import io
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIO = os.path.join(RAIZ, "Archive Studio Cloud.html")
MOTOR = os.path.join(RAIZ, "analyser", "reader.js")
JANELA = os.path.join(RAIZ, "analyser", "studio-reader.html")

# o mesmo id que o iframe do Studio pede em src="about:blank#..."
ASSET_ID = "b7c21d44-9f0e-4a63-8e55-2f1a90c6d3b2"
MARCA = "/*READER*/"


def ler(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()


def main():
    motor = ler(MOTOR)
    janela = ler(JANELA)
    if MARCA not in janela:
        sys.exit("analyser/studio-reader.html perdeu a marca %s — sem ela não sei "
                 "onde colar o motor." % MARCA)
    pagina = janela.replace(MARCA, motor)

    bruto = pagina.encode("utf-8")
    # mtime a zero para o ficheiro não mudar quando o conteúdo é o mesmo
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as g:
        g.write(bruto)
    dados = base64.b64encode(buf.getvalue()).decode("ascii")

    linhas = ler(STUDIO).split("\n")
    if len(linhas) < 382:
        sys.exit("O Archive Studio não tem a forma que eu esperava.")

    assets = json.loads(linhas[369])
    novo = ASSET_ID not in assets
    assets[ASSET_ID] = {"mime": "text/html", "compressed": True, "data": dados}
    # Este JSON vive dentro de um <script>: tudo em ASCII e a barra de
    # </script> escapada, senao o bloco fecha a meio e o Studio nao abre.
    linhas[369] = json.dumps(assets, ensure_ascii=True,
                             separators=(",", ":")).replace("</", "<\\/")

    # o bundler so monta como pagina o que estiver na lista page_order;
    # sem isto o iframe fica em branco
    ordem = json.loads(linhas[377])
    if ASSET_ID not in ordem:
        ordem.append(ASSET_ID)
        linhas[377] = json.dumps(ordem, ensure_ascii=True, separators=(",", ":"))

    if ("about:blank#" + ASSET_ID) not in linhas[381]:
        sys.exit("O Studio não tem a janela do leitor. Falta ligar o iframe "
                 "a about:blank#" + ASSET_ID + ".")

    with io.open(STUDIO, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    print("%s o leitor no Studio: %d KB de página, %d KB comprimidos."
          % ("Pus" if novo else "Actualizei", len(bruto) // 1024, len(buf.getvalue()) // 1024))


if __name__ == "__main__":
    main()
