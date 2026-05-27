#!/usr/bin/env python3
"""Daily themed educational email routine powered by Claude.

Envio (executado pelo Claude Code após gerar o conteúdo):
  1. Gmail MCP  → mcp__Gmail__create_draft / send  (preferencial)
  2. Zapier     → mcp__Zapier__gmail_send_email     (fallback se MCP falhar)
"""

import json
import os
import random
import sys
from datetime import date, datetime

import anthropic

HISTORICO_PATH = os.path.expanduser("~/historico_emails.json")
DESTINATARIO = "artur.pmoreira@gmail.com"

TEMAS = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}

SUBTEMAS_BASE = {
    "Gastronomia": [
        "fermentação artesanal", "especiarias medievais", "culinária molecular",
        "pão sourdough", "queijos de origem controlada", "vinagres balsâmicos",
        "técnicas de defumação", "cozinha de fusão", "chocolates de origem única",
        "cozinha japonesa kaiseki",
    ],
    "Música": [
        "jazz modal", "polifonia renascentista", "blues do delta do Mississippi",
        "música eletrônica concreta", "gamelan balinês", "música minimalista",
        "bossa nova e suas raízes", "flamenco andaluz", "ópera barroca",
        "música modal árabe makam",
    ],
    "História": [
        "a Rota da Seda", "a Biblioteca de Alexandria", "o Império Mongol",
        "as Guerras Púnicas", "a Revolução Científica do século XVII",
        "o comércio de especiarias no Índico", "a Conspiração de Catilina",
        "a Dinastia Tang e seu cosmopolitismo", "o Renascimento de Harlem",
        "as cidades-estado sumérias",
    ],
    "Artes": [
        "o pontilhismo de Seurat", "a escola Bauhaus", "a xilogravura japonesa ukiyo-e",
        "o expressionismo abstrato americano", "a arte islâmica geométrica",
        "o maneirismo italiano", "a escultura do período Helenístico",
        "a fotografia pictorialista", "a arte rupestre do Sahara",
        "o dadaísmo e suas provocações",
    ],
}


def carregar_historico():
    if os.path.exists(HISTORICO_PATH):
        with open(HISTORICO_PATH) as f:
            return json.load(f)
    return []


def salvar_historico(historico):
    with open(HISTORICO_PATH, "w") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


def escolher_subtema(tema, usados):
    candidatos = [s for s in SUBTEMAS_BASE.get(tema, []) if s not in usados]
    if not candidatos:
        # se todos já foram usados, recomeça
        candidatos = SUBTEMAS_BASE.get(tema, ["tópico geral"])
    return random.choice(candidatos)


def gerar_email(tema, emoji, subtema):
    client = anthropic.Anthropic()
    prompt = f"""Você é um autor de newsletters educativas em português brasileiro.
Escreva um email educativo e envolvente sobre o subtema "{subtema}" dentro do tema "{tema} {emoji}".

O email deve:
- Ter um assunto cativante (prefixado com "Assunto: ")
- Começar com uma saudação calorosa
- Apresentar 3-4 fatos fascinantes e pouco conhecidos sobre o subtema
- Incluir uma curiosidade ou anedota histórica/cultural
- Terminar com uma reflexão instigante ou pergunta para o leitor
- Ser escrito em tom culto mas acessível, com personalidade
- Ter entre 350 e 500 palavras no corpo

Formate assim:
Assunto: <assunto aqui>

<corpo do email aqui>
"""
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def parse_email(raw):
    lines = raw.strip().splitlines()
    assunto = ""
    corpo_lines = []
    corpo_iniciado = False
    for line in lines:
        if line.startswith("Assunto:") and not corpo_iniciado:
            assunto = line.replace("Assunto:", "").strip()
        elif assunto and not corpo_iniciado and line.strip() == "":
            corpo_iniciado = True
        elif corpo_iniciado:
            corpo_lines.append(line)
    corpo = "\n".join(corpo_lines).strip()
    return assunto, corpo


def main():
    historico = carregar_historico()
    day = date.today().weekday()

    if day not in TEMAS:
        print(f"Dia {day} não tem tema configurado. Nada a fazer.")
        sys.exit(0)

    tema, emoji = TEMAS[day]
    usados = [e["subtema"] for e in historico if e["tema"] == tema]
    subtema = escolher_subtema(tema, usados)

    print(f"Tema: {tema} {emoji}")
    print(f"Subtema escolhido: {subtema}")
    print(f"Subtemas já usados ({len(usados)}): {usados[-5:] if usados else '(nenhum)'}")
    print("\nGerando conteúdo...")

    raw = gerar_email(tema, emoji, subtema)
    assunto, corpo = parse_email(raw)

    print(f"\nAssunto: {assunto}")
    print(f"\n--- CORPO ---\n{corpo[:300]}...\n")

    return {
        "tema": tema,
        "subtema": subtema,
        "assunto": assunto,
        "corpo": corpo,
        "historico": historico,
    }


if __name__ == "__main__":
    result = main()
    print("\nScript concluído. Use as funções importadas para envio via MCP.")
