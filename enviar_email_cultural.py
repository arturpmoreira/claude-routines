#!/usr/bin/env python3
"""
Rotina diária: gera e envia um email cultural temático via Claude + Gmail.

Temas por dia da semana:
  Segunda (0): Gastronomia 🍽️
  Terça   (1): Música 🎵
  Quarta  (2): História 🏛️
  Quinta  (3): Artes 🎨
  Sexta–Dom: sem envio
"""

import json
import os
import sys
from datetime import date

import anthropic

# ── Configuração ───────────────────────────────────────────────────────────────

DESTINATARIO = "artur.pmoreira@gmail.com"
HISTORICO_PATH = os.path.expanduser("~/historico_emails.json")

TEMAS = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}

# ── Carregar histórico ─────────────────────────────────────────────────────────

def carregar_historico():
    if os.path.exists(HISTORICO_PATH):
        with open(HISTORICO_PATH) as f:
            return json.load(f)
    return []


def salvar_historico(historico):
    with open(HISTORICO_PATH, "w") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)

# ── Gerar conteúdo via Claude ──────────────────────────────────────────────────

def escolher_subtema(cliente, tema, usados):
    usados_txt = "\n".join(f"- {s}" for s in usados) if usados else "(nenhum ainda)"
    prompt = f"""Você é um curador cultural. O tema do dia é **{tema}**.

Subtemas já abordados anteriormente (NÃO repita nenhum destes):
{usados_txt}

Escolha UM subtema específico, interessante e diferente dos acima.
Responda APENAS com o nome do subtema, sem explicações."""

    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=100,
        messages=[{"role": "user", "content": prompt}],
    )
    return resposta.content[0].text.strip()


def gerar_email(cliente, tema, emoji, subtema):
    prompt = f"""Você é um escritor culto e apaixonado. Escreva um email cultural sobre:

Tema: {tema} {emoji}
Subtema: {subtema}

O email deve:
- Ter um assunto envolvente na primeira linha, prefixado com "ASSUNTO: "
- Conter 3–4 parágrafos ricos em informação e curiosidades
- Ser escrito em português brasileiro, tom amigável e aprofundado
- Terminar com uma curiosidade ou reflexão instigante
- Usar HTML simples (p, b, em, blockquote) para formatação

Formato da resposta:
ASSUNTO: <assunto aqui>

<html do corpo do email>"""

    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    texto = resposta.content[0].text.strip()

    linhas = texto.splitlines()
    assunto = ""
    corpo_linhas = []
    for i, linha in enumerate(linhas):
        if linha.startswith("ASSUNTO:"):
            assunto = linha.replace("ASSUNTO:", "").strip()
        else:
            corpo_linhas.append(linha)
    corpo = "\n".join(corpo_linhas).strip()
    return assunto, corpo

# ── Envio via Gmail MCP ────────────────────────────────────────────────────────
# O envio é feito pelo agente Claude Code usando mcp__Zapier__gmail_send_email
# ou mcp__Gmail__*. Esta função retorna os dados para o agente usar.

def montar_payload_envio(destinatario, assunto, corpo):
    return {
        "to": destinatario,
        "subject": assunto,
        "body": corpo,
    }

# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    hoje = date.today()
    dia_semana = hoje.weekday()

    if dia_semana not in TEMAS:
        nomes = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        print(f"Hoje é {nomes[dia_semana]} ({hoje}) — sem tema definido. Rotina encerrada.")
        return None

    tema, emoji = TEMAS[dia_semana]
    historico = carregar_historico()
    usados = [e["subtema"] for e in historico if e["tema"] == tema]

    print(f"Tema: {tema} {emoji}")
    print(f"Subtemas já usados ({len(usados)}):")
    for s in usados[-10:]:
        print(f"  - {s}")

    cliente = anthropic.Anthropic()

    print("\nEscolhendo subtema...")
    subtema = escolher_subtema(cliente, tema, usados)
    print(f"Subtema escolhido: {subtema}")

    print("Gerando email...")
    assunto, corpo = gerar_email(cliente, tema, emoji, subtema)
    print(f"Assunto: {assunto}")

    payload = montar_payload_envio(DESTINATARIO, assunto, corpo)

    # Registrar no histórico
    entrada = {
        "data": str(hoje),
        "tema": tema,
        "subtema": subtema,
        "assunto": assunto,
    }
    historico.append(entrada)
    salvar_historico(historico)
    print("Histórico atualizado.")

    return payload


if __name__ == "__main__":
    resultado = main()
    if resultado:
        # Quando rodado diretamente, imprime o payload para o agente enviar
        print("\n--- PAYLOAD PARA ENVIO ---")
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
