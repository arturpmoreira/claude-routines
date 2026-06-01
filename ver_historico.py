import json
import os
from datetime import date

# Carregar histórico
historico_path = os.path.expanduser("~/historico_emails.json")
if os.path.exists(historico_path):
    with open(historico_path) as f:
        historico = json.load(f)
else:
    historico = []

# Identificar dia e tema base
day = date.today().weekday()
temas = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}
tema_do_dia, emoji = temas[day]

# Extrair subtemas já usados para este tema
usados = [
    e["subtema"]
    for e in historico
    if e["tema"] == tema_do_dia
]

print(f"Tema: {tema_do_dia} {emoji}")
print(f"Subtemas já usados ({len(usados)}):")
for s in usados[-10:]:  # mostra os 10 mais recentes
    print(f"  - {s}")
