#!/usr/bin/env bash
# Instala os verificadores de Pine numa pasta à parte. Uso: bash preparar.sh /tmp/pine
set -euo pipefail
aqui="$(cd "$(dirname "$0")" && pwd)"; dir="${1:-/tmp/pine}"
mkdir -p "$dir"; cp "$aqui"/*.mjs "$aqui"/verifica.py "$dir"/; cd "$dir"
[ -f package.json ] || echo '{"name":"pine","private":true,"type":"module"}' > package.json
npm i --silent --no-audit --no-fund --ignore-scripts pinescript-v6-validator@0.4.3 pinets@0.13.1 &
python3 -m venv py && py/bin/pip install -q --disable-pip-version-check pynescript==0.3.0
wait $!
echo "Pronto em $dir"
