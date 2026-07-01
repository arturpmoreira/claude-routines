# Routine: Curiosidade Cultural Diária

Envia um email com uma curiosidade cultural aprofundada para artur.pmoreira@gmail.com. Leitura de 5 a 7 minutos.

## Passo 1 — Identificar o tema do dia e evitar repetições

`historico_emails.json`, na raiz deste repositório, é o registro persistente de todas as curiosidades já enviadas (tema + subtema). Como cada execução roda em um container efêmero, esse arquivo — e não `~/historico_emails.json` — é a única fonte confiável de histórico entre execuções; ele precisa estar commitado em `main` para que a próxima execução o enxergue.

Execute em Python via Bash:

```python
import json
import os
from datetime import date

historico_path = "historico_emails.json"  # raiz do repo
if os.path.exists(historico_path):
    with open(historico_path) as f:
        historico = json.load(f)
else:
    historico = []

day = date.today().weekday()
temas = {
    0: ("Gastronomia", "🍽️"),
    1: ("Música", "🎵"),
    2: ("História", "🏛️"),
    3: ("Artes", "🎨"),
}
tema_do_dia, emoji = temas.get(day, list(temas.values())[-1])

usados = [e["subtema"] for e in historico if e["tema"] == tema_do_dia]

print(f"Tema: {tema_do_dia} {emoji}")
print(f"Subtemas já usados ({len(usados)}):")
for s in usados[-10:]:
    print(f"  - {s}")
```

Se o dia não estiver mapeado (sex/sab/dom), escolha o tema mais recente da semana.

## Passo 2 — Pesquisar conteúdo

Use WebSearch para encontrar algo genuinamente interessante dentro do tema do dia, que **não coincida** com nenhum item da lista de subtemas já usados. Faça 2 ou 3 buscas se necessário para ter material suficiente. Fuja do óbvio.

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

## Passo 4 — Enviar o email

Envie o email para artur.pmoreira@gmail.com usando a ferramenta de envio de email disponível (ex.: Zapier `gmail_send_email`). Se o envio direto falhar repetidamente, crie um rascunho no Gmail como fallback e avise explicitamente que o envio automático falhou.

## Passo 5 — Atualizar o histórico

Adicione uma entrada ao final de `historico_emails.json` na raiz do repositório com `data`, `tema`, `subtema` e `assunto` do email enviado hoje, e faça commit + push desse arquivo. Sem esse passo, a deduplicação do Passo 1 não funciona nas próximas execuções.

## Critério de sucesso

- 4 a 5 parágrafos no corpo
- Assunto com título específico e emoji do tema
- Subtema inédito em relação ao histórico registrado em `historico_emails.json`
- 1 sugestão concreta no final com tempo estimado
- Email **enviado** (não rascunho) — ou, na falha do envio automático, rascunho criado e falha reportada
- `historico_emails.json` atualizado e commitado
