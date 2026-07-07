"""Rotina de e-mail temático diário.

Cada dia da semana tem um tema fixo. O histórico (historico_emails.json,
neste mesmo diretório) guarda os subtemas já usados para cada tema, para
que o agente que dispara o e-mail (Claude, via rotina agendada) escolha
sempre um assunto novo e componha o conteúdo antes de enviar.

Uso:
    contexto()                                  -> tema, emoji, subtemas já usados
    registrar_envio(tema, subtema, assunto)      -> grava o envio no histórico
"""

import json
import os
from datetime import date

HISTORICO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "historico_emails.json")

TEMAS = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}


def carregar_historico(path=HISTORICO_PATH):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return []


def salvar_historico(historico, path=HISTORICO_PATH):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)
        f.write("\n")


def contexto(today=None, path=HISTORICO_PATH):
    """Retorna (tema, emoji, subtemas_usados) para o dia informado (hoje por padrão).

    Sábado e domingo não têm tema definido; retorna None nesse caso.
    """
    today = today or date.today()
    par = TEMAS.get(today.weekday())
    if par is None:
        return None
    tema, emoji = par
    historico = carregar_historico(path)
    usados = [e["subtema"] for e in historico if e["tema"] == tema]
    return tema, emoji, usados


def registrar_envio(tema, subtema, assunto, path=HISTORICO_PATH):
    historico = carregar_historico(path)
    historico.append(
        {
            "data": date.today().isoformat(),
            "tema": tema,
            "subtema": subtema,
            "assunto": assunto,
        }
    )
    salvar_historico(historico, path)
    return historico


if __name__ == "__main__":
    resultado = contexto()
    if resultado is None:
        print("Hoje é fim de semana: nenhum tema definido, nenhum e-mail a enviar.")
    else:
        tema_do_dia, emoji, usados = resultado
        print(f"Tema: {tema_do_dia} {emoji}")
        print(f"Subtemas já usados ({len(usados)}):")
        for s in usados[-10:]:
            print(f"  - {s}")
