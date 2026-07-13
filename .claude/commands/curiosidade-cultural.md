# Routine: Curiosidade Cultural Diária

Envia um email com uma curiosidade cultural aprofundada para artur.pmoreira@gmail.com. Leitura de 5 a 7 minutos.

## Passo 1 — Identificar o tema do dia e evitar repetições

Execute:

```bash
cd curiosidade_cultural && python3 pick_tema.py
```

O script imprime o tema do dia (com fallback para sex/sáb/dom) e os subtemas já usados nesse tema. **Não escolha nenhum desses subtemas na pesquisa.**

## Passo 2 — Pesquisar conteúdo

Use WebSearch para encontrar algo genuinamente interessante dentro do tema do dia, diferente de tudo que já foi listado no Passo 1. Faça 2 ou 3 buscas se necessário para ter material suficiente. Fuja do óbvio.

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

Tente, nesta ordem:

1. `mcp__Zapier__gmail_send_email` para artur.pmoreira@gmail.com com o assunto e corpo do Passo 3.
2. Se a ferramenta travar/der timeout (isso já aconteceu em execuções anteriores — ver histórico), **não presuma sucesso**. Crie um rascunho com `mcp__Gmail__create_draft` como fallback, para que o envio final seja manual, e registre isso claramente no histórico.

**Nunca marque `"enviado": true` sem confirmar por busca em `mcp__Gmail__search_threads` com `in:sent subject:"..."` que a mensagem realmente chegou à caixa de Enviados.** Execuções passadas registraram envios que nunca aconteceram — o histórico ficou incorreto por semanas até ser auditado em 2026-07-13.

## Passo 5 — Registrar o subtema usado

Após o Passo 4 (enviado ou rascunho), registre o subtema para evitar repeti-lo nas próximas execuções:

```bash
cd curiosidade_cultural && python3 pick_tema.py --record "Título específico do subtema usado hoje"
```

Edite manualmente o registro em `historico_emails.json` para incluir `"enviado"` (true somente se confirmado em Sent) e, se aplicável, `"draft_id"`.

## Critério de sucesso

- 4 a 5 parágrafos no corpo
- Assunto com título específico e emoji do tema
- Subtema diferente de todos os já listados no Passo 1
- 1 sugestão concreta no final com tempo estimado
- Envio **confirmado** em Gmail Sent, ou rascunho criado e sinalizado como pendente
- Subtema **registrado** em `curiosidade_cultural/historico_emails.json` com status real de envio
