#!/usr/bin/env python3
"""
Identifies today's cultural theme and lists subthemes already covered,
so the daily curiosity email never repeats a topic.

Usage:
  python pick_tema.py                  # show today's theme + used subthemes
  python pick_tema.py --record "TEXTO" # append today's chosen subtheme to history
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
    return {"history": []}


def save_historico(data):
    with open(HISTORICO_FILE, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def tema_do_dia(weekday):
    if weekday in TEMAS:
        return TEMAS[weekday]
    # sex/sab/dom: sem tema mapeado, usa o tema mais recente da semana (quinta)
    return TEMAS[3]


def subtemas_usados(history, tema):
    return [e["subtema"] for e in history if e["tema"] == tema]


def main():
    data = load_historico()
    history = data["history"]

    today = date.today()
    tema, emoji = tema_do_dia(today.weekday())
    usados = subtemas_usados(history, tema)

    if "--record" in sys.argv:
        idx = sys.argv.index("--record")
        subtema = sys.argv[idx + 1]
        history.append({"date": str(today), "tema": tema, "subtema": subtema})
        data["history"] = history
        save_historico(data)
        print(f"✅ historico_emails.json atualizado: [{tema}] {subtema}")
        return

    print(f"Tema: {tema} {emoji}")
    print(f"Subtemas já usados ({len(usados)}):")
    for s in usados[-10:]:
        print(f"  - {s}")


if __name__ == "__main__":
    main()
