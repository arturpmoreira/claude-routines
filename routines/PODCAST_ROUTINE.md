# Rotina: Radar de Podcasts Semanal

**Quando executar:** toda sexta-feira  
**Destinatário:** artur.pmoreira@gmail.com  
**Script:** `routines/podcast_monitor.py`

---

## Passos de Execução

### 1. Calcular janela e tentar RSS
```bash
python3 routines/podcast_monitor.py
```
O script imprime:
- Datas da semana (PT e EN) para uso nas queries
- Para cada podcast: resultado do RSS ou lista de queries a executar

---

### 2. Cascata por podcast (para cada um que falhou no RSS)

#### Estratégia B — WebSearch Geral
Execute as queries B sugeridas pelo script. Analise se algum resultado contém **data explícita** dentro da janela (segunda a sexta desta semana).

- **Data explícita encontrada** → status `✅ confirmado`
- **Indicador relativo** ("há 2 dias", "yesterday") → status `⚠️ provável`
- **Nada relevante** → avançar para Estratégia C

#### Estratégia C — YouTube
Execute as queries C sugeridas pelo script (usam `site:youtube.com`). Procure vídeos publicados esta semana.

Se um vídeo aparecer:
1. Anote o título
2. Execute busca complementar para confirmar data: `"[título exato]" data publicação`
- **Data confirmada na janela** → `✅ confirmado`
- **Data ambígua/indisponível** → `⚠️ provável`
- **Nada encontrado** → `📭`

#### Estratégia D — Fallback
Se B e C falharam: `📭` — sem episódio confirmado esta semana.

---

### 3. Montar e enviar relatório

Após rodar todas as estratégias, use `build_html_report()` do script para gerar o HTML e envie via Gmail MCP:

```python
from routines.podcast_monitor import build_html_report, calcular_janela

inicio, fim, segunda, hoje = calcular_janela()
# results = lista montada com os resultados de cada estratégia
html = build_html_report(results, segunda, hoje)
```

Depois crie o rascunho com `mcp__Gmail__create_draft` e tente enviar com `mcp__Zapier__gmail_send_email`.

---

## Regra Crítica de Datas

Só confirma `✅` se a data estiver **explicitamente mencionada** na janela:
- Início: domingo 12h00 (12h antes da segunda)
- Fim: sexta 23h59

Sem data explícita = `⚠️` no máximo. Nunca inferir data a partir de numeração de episódio.

---

## Queries YouTube — Modelo

Para cada podcast, as três queries a executar no WebSearch (estratégia C):

| Query | Objetivo |
|---|---|
| `site:youtube.com @canal MÊS ANO` | Vídeos recentes do canal |
| `site:youtube.com "Nome Podcast" mês de ano` | Busca pelo nome + período |
| `site:youtube.com "Nome Podcast" novo episódio semana` | Upload mais recente |

Se um título aparecer nos resultados, execute busca adicional para confirmar data:
```
"[título do vídeo]" data publicação youtube
```

---

## Podcasts Monitorados

| ID | Podcast | Flag | Canal YT |
|---|---|---|---|
| os_socios | Os Sócios Podcast | 🇧🇷 | @ossocios |
| market_makers | Market Makers | 🇧🇷 | @marketmakers |
| outliers | Outliers (XP/InfoMoney) | 🇧🇷 | @OutliersInfoMoney |
| curioso_mercado | Curioso Mercado | 🇧🇷 | @curiosomercado |
| cafe_com_ferri | Café com Ferri | 🇧🇷 | @podcastcafecomferri |
| stock_pickers | Stock Pickers (InfoMoney) | 🇧🇷 | @StockPickers |
| do_zero_ao_topo | Do Zero ao Topo | 🇧🇷 | @dozeroaotopo |
| ben_shapiro | The Ben Shapiro Show | 🌎 | @BenShapiro |
| lex_fridman | Lex Fridman Podcast | 🌎 | @lexfridman |
| tim_ferriss | The Tim Ferriss Show | 🌎 | @timferriss |
| diary_of_a_ceo | The Diary of a CEO | 🌎 | @TheDiaryOfACEO |
| freakonomics | Freakonomics Radio | 🌎 | @FreakonomicsRadio |
