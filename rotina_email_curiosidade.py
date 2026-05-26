"""
Rotina diária de emails de curiosidade.

Temas por dia da semana:
  Segunda (0): Gastronomia
  Terça   (1): Música
  Quarta  (2): História
  Quinta  (3): Artes

Execução esperada: uma vez por dia via cron ou Claude Code on the web.
O histórico é mantido em ~/historico_emails.json.
"""

import json
import os
from datetime import date

HISTORICO_PATH = os.path.expanduser("~/historico_emails.json")

TEMAS = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}


def carregar_historico() -> list[dict]:
    if os.path.exists(HISTORICO_PATH):
        with open(HISTORICO_PATH) as f:
            return json.load(f)
    return []


def salvar_historico(historico: list[dict]) -> None:
    with open(HISTORICO_PATH, "w") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


def subtemas_usados(historico: list[dict], tema: str) -> list[str]:
    return [e["subtema"] for e in historico if e["tema"] == tema]


def registrar_envio(historico: list[dict], tema: str, subtema: str, assunto: str, draft_id: str) -> list[dict]:
    historico.append({
        "data": date.today().isoformat(),
        "tema": tema,
        "subtema": subtema,
        "assunto": assunto,
        "draft_id": draft_id,
    })
    return historico


def status_do_dia() -> None:
    """Imprime o tema do dia e subtemas já usados (usado para debug / inspeção manual)."""
    day = date.today().weekday()
    if day not in TEMAS:
        print(f"Hoje ({date.today().strftime('%A')}) não há rotina de email.")
        return

    tema, emoji = TEMAS[day]
    historico = carregar_historico()
    usados = subtemas_usados(historico, tema)

    print(f"Tema: {tema} {emoji}")
    print(f"Subtemas já usados ({len(usados)}):")
    for s in usados[-10:]:
        print(f"  - {s}")


if __name__ == "__main__":
    status_do_dia()
