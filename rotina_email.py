#!/usr/bin/env python3
"""
Rotina de emails temáticos diários.
Gera e envia um email educativo sobre um subtema novo do tema do dia.

Uso: python rotina_email.py [--dry-run]
  --dry-run: gera o conteúdo mas não envia nem salva no histórico

Variáveis de ambiente necessárias:
  ANTHROPIC_API_KEY  - chave da API Anthropic
  EMAIL_DESTINATARIO - email do destinatário (padrão: artur.pmoreira@gmail.com)

Envio de email (escolha um):
  GMAIL_SENDER      + GMAIL_APP_PASSWORD  -> envia via Gmail SMTP
  (sem variáveis)                          -> apenas imprime o email
"""

import json
import os
import sys
import smtplib
from datetime import date
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import anthropic

TEMAS = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}

DESTINATARIO = os.environ.get("EMAIL_DESTINATARIO", "artur.pmoreira@gmail.com")
HISTORICO_PATH = os.path.expanduser("~/historico_emails.json")


def carregar_historico():
    if os.path.exists(HISTORICO_PATH):
        with open(HISTORICO_PATH) as f:
            return json.load(f)
    return []


def salvar_historico(historico):
    with open(HISTORICO_PATH, "w") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


def gerar_email(tema, emoji, subtemas_usados):
    client = anthropic.Anthropic()

    usados_str = ", ".join(subtemas_usados) if subtemas_usados else "nenhum ainda"

    resposta = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1500,
        system="Você é um escritor criativo que cria emails educativos e envolventes em português brasileiro.",
        messages=[{
            "role": "user",
            "content": f"""Crie um email educativo sobre {tema} {emoji}.

Subtemas já usados (NÃO repita nenhum destes): {usados_str}

Escolha um subtema NOVO e específico dentro de {tema}.

Escreva um email com:
- Tom amigável e curioso, como uma carta de um amigo apaixonado pelo assunto
- Entre 250-400 palavras
- Uma curiosidade ou fato surpreendente
- Uma dica prática ou pergunta reflexiva no final

Responda EXATAMENTE neste formato (sem texto antes ou depois):
SUBTEMA: [nome do subtema escolhido]
ASSUNTO: [assunto do email, máx 60 caracteres]
CORPO:
[corpo completo do email, sem saudação genérica — comece direto no tema]""",
        }],
    )

    texto = resposta.content[0].text.strip()
    subtema = ""
    assunto = ""
    corpo_linhas = []
    em_corpo = False

    for linha in texto.split("\n"):
        if linha.startswith("SUBTEMA:"):
            subtema = linha.removeprefix("SUBTEMA:").strip()
        elif linha.startswith("ASSUNTO:"):
            assunto = linha.removeprefix("ASSUNTO:").strip()
        elif linha.startswith("CORPO:"):
            em_corpo = True
        elif em_corpo:
            corpo_linhas.append(linha)

    corpo = "\n".join(corpo_linhas).strip()
    return subtema, assunto, corpo


def enviar_email_smtp(assunto, corpo):
    sender = os.environ.get("GMAIL_SENDER")
    password = os.environ.get("GMAIL_APP_PASSWORD")

    if not sender or not password:
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = assunto
    msg["From"] = sender
    msg["To"] = DESTINATARIO

    corpo_html = corpo.replace("\n\n", "</p><p>").replace("\n", "<br>")
    corpo_html = f"<p>{corpo_html}</p>"

    msg.attach(MIMEText(corpo, "plain", "utf-8"))
    msg.attach(MIMEText(corpo_html, "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, DESTINATARIO, msg.as_string())

    return True


def main():
    dry_run = "--dry-run" in sys.argv

    day = date.today().weekday()
    dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]

    if day not in TEMAS:
        print(f"Hoje ({dias[day]}) não há tema programado. Nenhum email enviado.")
        sys.exit(0)

    tema, emoji = TEMAS[day]
    historico = carregar_historico()
    subtemas_usados = [e["subtema"] for e in historico if e["tema"] == tema]

    print(f"Tema do dia ({dias[day]}): {tema} {emoji}")
    print(f"Subtemas já usados: {len(subtemas_usados)}")

    print("\nGerando conteúdo com Claude...")
    subtema, assunto, corpo = gerar_email(tema, emoji, subtemas_usados)

    print(f"\nSubtema escolhido: {subtema}")
    print(f"Assunto: {assunto}")
    print(f"\n{'='*50}")
    print(corpo)
    print(f"{'='*50}\n")

    if dry_run:
        print("[dry-run] Email não enviado, histórico não atualizado.")
        return

    enviado = enviar_email_smtp(assunto, corpo)
    if enviado:
        print(f"Email enviado para {DESTINATARIO} via Gmail SMTP.")
    else:
        print("Variáveis GMAIL_SENDER/GMAIL_APP_PASSWORD não configuradas.")
        print("Configure-as para habilitar o envio automático.")

    entrada = {
        "data": date.today().isoformat(),
        "tema": tema,
        "subtema": subtema,
        "assunto": assunto,
        "enviado": enviado,
    }
    historico.append(entrada)
    salvar_historico(historico)
    print(f"Histórico salvo em {HISTORICO_PATH} (total: {len(historico)} entradas).")


if __name__ == "__main__":
    main()
