#!/usr/bin/env python3
"""
Determina o tema cultural do dia e lista os subtemas já usados nesse tema,
para a etapa de pesquisa evitar repetir assuntos recentes.

Usage:
  python pick_tema.py                    # mostra tema do dia + subtemas usados
  python pick_tema.py --record "Subtema" # registra o subtema enviado hoje
"""
import json
import sys
from pathlib import Path
from datetime import date

DIR = Path(__file__).parent
HISTORICO_FILE = DIR / "historico_emails.json"

TEMAS = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}


def load_historico():
    if HISTORICO_FILE.exists():
        with open(HISTORICO_FILE) as f:
            return json.load(f)
    return []


def save_historico(historico):
    with open(HISTORICO_FILE, "w") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


def tema_do_dia():
    day = date.today().weekday()
    if day in TEMAS:
        return TEMAS[day]
    # sex/sab/dom: repete o último tema mapeado da semana (quinta = 3)
    return TEMAS[3]


def main():
    historico = load_historico()
    tema, emoji = tema_do_dia()

    if "--record" in sys.argv:
        idx = sys.argv.index("--record")
        subtema = sys.argv[idx + 1]
        historico.append({
            "data": str(date.today()),
            "tema": tema,
            "subtema": subtema,
        })
        save_historico(historico)
        print(f"✅ Registrado: [{tema}] {subtema}")
        return

    usados = [e["subtema"] for e in historico if e["tema"] == tema]

    print(f"Tema: {tema} {emoji}")
    print(f"Subtemas já usados ({len(usados)}):")
    for s in usados[-10:]:  # mostra os 10 mais recentes
        print(f"  - {s}")


if __name__ == "__main__":
    main()
