#!/usr/bin/env python3
"""
Identifies today's theme for the "Curiosidade Cultural Diaria" routine
and lists subthemes already covered, so the research step (WebSearch)
avoids repeating a subject already sent by email.

Usage:
  python pick_theme.py                          # show theme + recently used subthemes
  python pick_theme.py --register "Subtema"      # append today's pick to the history
  python pick_theme.py --register "Subtema" --dry-run   # preview without saving
"""
import argparse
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
ULTIMO_DIA_MAPEADO = max(TEMAS)  # Sex/Sab/Dom reaproveitam o tema mais recente da semana


def load_historico():
    if HISTORICO_FILE.exists():
        with open(HISTORICO_FILE) as f:
            return json.load(f)
    return []


def save_historico(historico):
    with open(HISTORICO_FILE, "w") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


def tema_do_dia(weekday):
    return TEMAS.get(weekday, TEMAS[ULTIMO_DIA_MAPEADO])


def subtemas_usados(historico, tema):
    return [e["subtema"] for e in historico if e["tema"] == tema]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--register", metavar="SUBTEMA", help="registra o subtema de hoje no histórico")
    parser.add_argument("--dry-run", action="store_true", help="não grava o histórico")
    args = parser.parse_args()

    historico = load_historico()
    tema, emoji = tema_do_dia(date.today().weekday())
    usados = subtemas_usados(historico, tema)

    print(f"Tema: {tema} {emoji}")
    print(f"Subtemas já usados ({len(usados)}):")
    for s in usados[-10:]:
        print(f"  - {s}")

    if args.register:
        if args.register in usados:
            print(f"\n⚠️ '{args.register}' já consta no histórico para {tema}.", file=sys.stderr)
        if not args.dry_run:
            historico.append({
                "date": str(date.today()),
                "tema": tema,
                "subtema": args.register,
            })
            save_historico(historico)
            print(f"\n✅ historico_emails.json atualizado ({str(date.today())})")
        else:
            print("\n(dry-run: historico_emails.json não foi alterado)")


if __name__ == "__main__":
    main()
