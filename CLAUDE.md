# Claude Routines

Rotinas automatizadas executadas pelo Claude Code.

## Rotina diária de email educativo

**Script:** `email_routine.py`  
**Histórico:** `~/historico_emails.json`  
**Destinatário:** artur.pmoreira@gmail.com

### Como executar

1. Rodar o script para gerar conteúdo:
   ```
   python3 email_routine.py
   ```
2. O script imprime o assunto e corpo do email gerado.
3. Enviar o email seguindo a **ordem de prioridade abaixo**.

### Ordem de prioridade para envio

**1. Gmail MCP (preferencial)**  
Usar a ferramenta `mcp__Gmail__create_draft` ou equivalente de envio direto.  
É a opção principal — não consome tasks do Zapier.

**2. Zapier Gmail (fallback)**  
Usar `mcp__Zapier__gmail_send_email` apenas se o Gmail MCP falhar ou não estiver disponível.  
O Zapier tem limite mensal de tasks; usar só quando necessário.

### Temas por dia da semana

| Dia | Tema |
|-----|------|
| Segunda | Gastronomia 🍽️ |
| Terça | Música 🎵 |
| Quarta | História 🏛️ |
| Quinta | Artes 🎨 |
| Sex/Sáb/Dom | Sem rotina |

### Histórico

O arquivo `~/historico_emails.json` registra cada email enviado com tema, subtema, assunto e data. O script evita repetir subtemas dentro do mesmo tema.
