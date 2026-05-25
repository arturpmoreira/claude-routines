# claude-routines

Rotinas diárias executadas pelo Claude Code.

## Rotina: Email Temático Diário

Execute toda manhã para enviar um email educativo sobre o tema do dia.

### Temas por dia da semana
- Segunda: Gastronomia 🍽️
- Terça: Música 🎵
- Quarta: História 🏛️
- Quinta: Artes 🎨
- Sexta–Domingo: sem envio

### Como executar

1. Verifique o tema do dia e subtemas já usados em `~/historico_emails.json`
2. Escolha um subtema novo (não repetido no histórico do mesmo tema)
3. Escreva um email educativo em português brasileiro (250–400 palavras) com:
   - Tom amigável e curioso
   - Uma curiosidade ou fato surpreendente sobre o subtema
   - Uma dica prática ou pergunta reflexiva no final
4. Envie para `artur.pmoreira@gmail.com` usando `mcp__Zapier__gmail_send_email`
5. Salve a entrada no histórico `~/historico_emails.json` com os campos:
   `data`, `tema`, `subtema`, `assunto`, `enviado`, `message_id`

### Estrutura do histórico (`~/historico_emails.json`)

```json
[
  {
    "data": "2026-05-25",
    "tema": "Gastronomia",
    "subtema": "Reação de Maillard",
    "assunto": "A Reação de Maillard: por que alimentos dourados são irresistíveis 🍽️",
    "enviado": true,
    "message_id": "19e5fb37600d8932"
  }
]
```

### Script auxiliar

`rotina_email.py` — use com `ANTHROPIC_API_KEY` configurada para gerar
conteúdo via Claude API de forma autônoma (sem sessão Claude Code ativa).
Suporta envio via Gmail SMTP com `GMAIL_SENDER` + `GMAIL_APP_PASSWORD`.
