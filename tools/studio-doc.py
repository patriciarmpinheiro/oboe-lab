#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Abrir e voltar a fechar o documento do Archive Studio.

O Studio é um ficheiro só, com a página inteira guardada como texto JSON
dentro de um <script>. Para lhe mexer à mão é preciso tirá-la de lá, editar,
e voltar a pô-la — e ao voltar a pô-la há duas regras que, se faltarem,
deixam o Studio a dar erro e sem abrir:

  · tudo em ASCII (o ficheiro é lido sem charset declarado);
  · a barra de </script> escapada, senão o bloco fecha a meio.

    python3 tools/studio-doc.py extract pagina.html
    python3 tools/studio-doc.py apply   pagina.html
"""

import io
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIO = os.path.join(RAIZ, "Archive Studio Cloud.html")
LINHA = 381          # a linha (0-indexada) que guarda o documento


def linhas():
    with io.open(STUDIO, encoding="utf-8") as f:
        return f.read().split("\n")


def dump(o, **kw):
    return json.dumps(o, ensure_ascii=True, **kw).replace("</", "<\\/")


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("extract", "apply"):
        sys.exit(__doc__)
    modo, caminho = sys.argv[1], sys.argv[2]
    L = linhas()

    if modo == "extract":
        with io.open(caminho, "w", encoding="utf-8") as f:
            f.write(json.loads(L[LINHA]))
        print("A página está em %s — edita e depois corre o apply." % caminho)
        return

    with io.open(caminho, encoding="utf-8") as f:
        doc = f.read()
    if "<x-dc>" not in doc:
        sys.exit("%s não parece a página do Studio." % caminho)
    L[LINHA] = dump(doc)
    with io.open(STUDIO, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("Posto de volta: %d caracteres." % len(doc))
    print("Se mexeste no leitor, corre também tools/build-studio-reader.py.")


if __name__ == "__main__":
    main()
