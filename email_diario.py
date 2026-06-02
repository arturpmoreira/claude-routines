#!/usr/bin/env python3
"""
Rotina de e-mail diário com curiosidades culturais.
Temas por dia: Seg=Gastronomia, Ter=Música, Qua=História, Qui=Artes.
"""

import json
import os
import sys
from datetime import date, datetime

import anthropic

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------

HISTORICO_PATH = os.path.expanduser("~/historico_emails.json")
DESTINATARIO = os.environ.get("EMAIL_DESTINATARIO", "artur.pmoreira@gmail.com")

TEMAS = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}

# ---------------------------------------------------------------------------
# Histórico
# ---------------------------------------------------------------------------


def carregar_historico() -> list[dict]:
    if os.path.exists(HISTORICO_PATH):
        with open(HISTORICO_PATH) as f:
            return json.load(f)
    return []


def salvar_historico(historico: list[dict]) -> None:
    with open(HISTORICO_PATH, "w") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Geração de conteúdo via Claude
# ---------------------------------------------------------------------------


def gerar_email(tema: str, emoji: str, subtemas_usados: list[str]) -> dict:
    client = anthropic.Anthropic()

    usados_str = (
        "\n".join(f"- {s}" for s in subtemas_usados)
        if subtemas_usados
        else "(nenhum ainda)"
    )

    prompt = f"""Você é um escritor de newsletters culturais em português brasileiro.

Tema de hoje: {tema} {emoji}
Subtemas já enviados anteriormente (NÃO repita nenhum destes):
{usados_str}

Sua tarefa:
1. Escolha um subtema específico e interessante dentro de "{tema}" que ainda não foi usado.
2. Escreva um e-mail curto (300–400 palavras) com uma curiosidade fascinante sobre esse subtema.
   - Comece com uma frase de abertura envolvente.
   - Inclua 2–3 fatos surpreendentes ou pouco conhecidos.
   - Termine com uma reflexão ou pergunta para o leitor.
   - Tom: acessível, curioso, levemente poético.

Responda APENAS com um JSON válido neste formato (sem markdown):
{{
  "subtema": "<nome do subtema escolhido>",
  "assunto": "<linha de assunto do e-mail, máx 60 caracteres>",
  "corpo": "<corpo completo do e-mail em texto puro, sem HTML>"
}}"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()
    return json.loads(raw)


# ---------------------------------------------------------------------------
# Envio via Gmail (Zapier MCP — chamado externamente quando disponível)
# Aqui apenas montamos o payload para quem quiser usar o MCP diretamente.
# ---------------------------------------------------------------------------


def montar_payload_email(assunto: str, corpo: str) -> dict:
    return {
        "to": DESTINATARIO,
        "subject": assunto,
        "body": corpo,
    }


# ---------------------------------------------------------------------------
# Ponto de entrada
# ---------------------------------------------------------------------------


def main() -> None:
    today = date.today()
    day = today.weekday()

    if day not in TEMAS:
        print(f"Hoje é {today.strftime('%A')} — sem e-mail programado.")
        sys.exit(0)

    tema, emoji = TEMAS[day]
    historico = carregar_historico()

    subtemas_usados = [e["subtema"] for e in historico if e["tema"] == tema]

    print(f"Tema: {tema} {emoji}")
    print(f"Subtemas já usados ({len(subtemas_usados)}):")
    for s in subtemas_usados[-10:]:
        print(f"  - {s}")
    print()

    print("Gerando conteúdo com Claude...")
    resultado = gerar_email(tema, emoji, subtemas_usados)

    subtema = resultado["subtema"]
    assunto = resultado["assunto"]
    corpo = resultado["corpo"]

    print(f"Subtema escolhido: {subtema}")
    print(f"Assunto: {assunto}")
    print()
    print("--- CORPO DO E-MAIL ---")
    print(corpo)
    print("--- FIM ---")
    print()

    # Salva no histórico
    historico.append(
        {
            "data": today.isoformat(),
            "tema": tema,
            "subtema": subtema,
            "assunto": assunto,
        }
    )
    salvar_historico(historico)
    print(f"Histórico atualizado: {HISTORICO_PATH}")

    # Exibe payload para envio (integração com Zapier/Gmail MCP)
    payload = montar_payload_email(assunto, corpo)
    print()
    print("Payload para envio:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
