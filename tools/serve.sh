#!/bin/sh
# Construit le jeu puis le sert sur le réseau Tailscale (port 8080).
# Ouvre ensuite http://<nom-du-pi>:8080 dans le navigateur de la tablette.
cd "$(dirname "$0")/.." || exit 1
python3 tools/build.py || exit 1
BIND=$(tailscale ip -4 2>/dev/null | head -n1)
BIND=${BIND:-127.0.0.1}
echo "Jeu servi sur http://$BIND:8080"
exec python3 -m http.server 8080 --bind "$BIND" --directory dist
