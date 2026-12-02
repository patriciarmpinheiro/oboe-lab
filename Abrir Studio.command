#!/bin/bash
# Abre o Archive Studio em http://localhost:47821 (o microfone so funciona assim).
cd "$(dirname "$0")"
( sleep 1; open "http://localhost:47821/Archive%20Studio%20Cloud.html" ) &
echo "Studio a correr em http://localhost:47821 — fecha esta janela para parar."
python3 -m http.server 47821 --bind 127.0.0.1
