#!/usr/bin/env bash
# togli-ricordi NID [NID ...]  (l'utente 14/12/2026, engrammi/PIANO-TOGLI-RICORDI.md): toglie ricordi interi dal Lux dell'agente.
# Mostra i testi e chiede conferma; mai durante una notturna; ferma lux-engrammi, toglie, lo riaccende; /salute e
# sentinella. Copia dei tre file del Lux in lux-1.x/*.pre-togli-<data> (rollback: servizio fermo, rimetterli al loro nome).
set -u
[ $# -ge 1 ] || { echo "uso: togli-ricordi NID [NID ...]"; exit 2; }
for n in "$@"; do [[ "$n" =~ ^[0-9]+$ ]] || { echo "nid non valido: $n"; exit 2; }; done
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
E=/data/memoria-episodica-affettiva/engrammi
PY=/data/venv-spacy/bin/python
if pgrep -f '/notte-memoria[.]sh|tagging35b[.]py' >/dev/null; then echo "notturna in corso: riprova dopo"; exit 1; fi
cd "$E" || exit 1
"$PY" lux_engrammi.py testi "$@" || exit 1
read -r -p "Tolgo questi ricordi dal Lux? (s/n) " ok
[ "$ok" = "s" ] || { echo "niente fatto"; exit 0; }
systemctl --user stop lux-engrammi
"$PY" lux_engrammi.py togli "$@"; esito=$?
systemctl --user start lux-engrammi
for _ in $(seq 60); do curl -sf -m 2 http://127.0.0.1:8132/salute >/dev/null && break; sleep 2; done
curl -sf -m 5 http://127.0.0.1:8132/salute | head -c 300; echo
"$PY" sentinella_lux.py | tail -3
exit $esito
