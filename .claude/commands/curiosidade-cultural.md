# Routine: Curiosidade Cultural Diária

Envia um email com uma curiosidade cultural aprofundada para artur.pmoreira@gmail.com. Leitura de 5 a 7 minutos.

## Passo 1 — Identificar o tema do dia

Execute em Python via Bash:

```python
from datetime import date
day = date.today().weekday()
temas = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}
print(day, temas.get(day, (None, None)))
```

Se o dia não estiver mapeado (sex/sab/dom), escolha o tema mais recente da semana.

## Passo 2 — Pesquisar conteúdo

Use WebSearch para encontrar algo genuinamente interessante dentro do tema do dia. Faça 2 ou 3 buscas se necessário para ter material suficiente. Fuja do óbvio.

### Foco por tema:
- **Gastronomia:** técnica, ingrediente, prato ou tradição com origem surpreendente. Explore história, geografia, bastidores.
- **Música:** curiosidade sobre composição, artista, instrumento ou gênero. Contextualize época, influências, o antes e o depois.
- **História:** episódio pequeno com consequência grande, ou inversão de narrativa conhecida. Fuja das guerras mundiais.
- **Artes:** detalhe escondido numa obra, técnica incomum, artista fora do circuito óbvio. O que estava em jogo, quem eram as pessoas.

## Passo 3 — Redigir o email

**Assunto:** `[EMOJI] [título específico da curiosidade]`

**Corpo:**
```
Artur,

[Parágrafo 1: o fato central — direto, específico, que prende a atenção]

[Parágrafo 2: o contexto — quem eram as pessoas, o que estava em jogo]

[Parágrafo 3: a virada ou consequência — o que mudou, o que aconteceu depois]

[Parágrafo 4: a camada mais profunda — a conexão inesperada, o detalhe que muda tudo]

[Parágrafo 5 (opcional): reflexão ou paralelo com o presente — só se fizer sentido]

→ [1 sugestão concreta com tempo estimado de exploração]
```

### Regras de tom:
- Sem listas, sem bullet points no corpo
- Sem "Hoje vamos explorar..." ou aberturas genéricas
- Direto ao ponto, como mensagem de um amigo curioso
- O assunto deve ser o título da curiosidade, nunca "Gastronomia do dia"
- Escreva como quem conta uma história, não como quem redige um artigo

## Passo 4 — Enviar via Playwright

Use as ferramentas do Playwright MCP para enviar o email:

1. Navegue para https://mail.google.com e aguarde carregar
2. Clique no botão "Escrever" (ou "Compose")
3. No campo "Para", digite: artur.pmoreira@gmail.com
4. No campo "Assunto", cole o assunto do email
5. Clique na área do corpo da mensagem e cole o texto usando `browser_type`
6. Clique no botão "Enviar"
7. Confirme que o Gmail exibiu "Mensagem enviada" na barra inferior

## Critério de sucesso

- 4 a 5 parágrafos no corpo
- Assunto com título específico e emoji do tema
- 1 sugestão concreta no final com tempo estimado
- Email **enviado** (não rascunho) — confirmado pelo aviso "Mensagem enviada"
