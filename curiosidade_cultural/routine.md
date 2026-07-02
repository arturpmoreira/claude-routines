# Rotina: Curiosidade Cultural Diária

Envia um email com uma curiosidade cultural aprofundada para artur.pmoreira@gmail.com. Leitura de 5 a 7 minutos.

## Como executar
Abra esta rotina no Claude Code (com Gmail ou navegador habilitado) e execute o prompt abaixo.

---

## Prompt

### Passo 1 — Identificar o tema do dia e evitar repetição

Execute:

```bash
cd curiosidade_cultural && python3 pick_theme.py
```

O script mostra o tema do dia (Gastronomia, Música, História ou Artes) e os subtemas já usados
para esse tema no histórico. **Não escolha um assunto que já apareça nessa lista.**

### Passo 2 — Pesquisar conteúdo

Use WebSearch para encontrar algo genuinamente interessante dentro do tema do dia, diferente de
tudo que já foi enviado. Faça 2 ou 3 buscas se necessário para ter material suficiente. Fuja do óbvio.

Foco por tema:
- **Gastronomia:** técnica, ingrediente, prato ou tradição com origem surpreendente. Explore história, geografia, bastidores.
- **Música:** curiosidade sobre composição, artista, instrumento ou gênero. Contextualize época, influências, o antes e o depois.
- **História:** episódio pequeno com consequência grande, ou inversão de narrativa conhecida. Fuja das guerras mundiais.
- **Artes:** detalhe escondido numa obra, técnica incomum, artista fora do circuito óbvio. O que estava em jogo, quem eram as pessoas.

### Passo 3 — Redigir o email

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

Regras de tom:
- Sem listas, sem bullet points no corpo
- Sem "Hoje vamos explorar..." ou aberturas genéricas
- Direto ao ponto, como mensagem de um amigo curioso
- O assunto deve ser o título da curiosidade, nunca "Gastronomia do dia"
- Escreva como quem conta uma história, não como quem redige um artigo

### Passo 4 — Enviar

Envie o email para artur.pmoreira@gmail.com (via Gmail MCP ou navegador). Confirme que a mensagem
foi realmente enviada, não deixada como rascunho.

### Passo 5 — Registrar no histórico

Depois de confirmar o envio, registre o subtema usado para não repeti-lo em execuções futuras:

```bash
cd curiosidade_cultural && python3 pick_theme.py --register "Título específico da curiosidade"
```

## Critério de sucesso

- 4 a 5 parágrafos no corpo
- Assunto com título específico e emoji do tema
- Subtema diferente de tudo já listado no histórico para aquele tema
- 1 sugestão concreta no final com tempo estimado
- Email **enviado** (não rascunho)
- Histórico atualizado com o subtema de hoje (Passo 5)
