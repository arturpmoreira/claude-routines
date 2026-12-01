# Prompt — Radar de Podcasts Semanal

Cole este prompt inteiro em uma sessão do Claude Code toda sexta-feira.

---

## INÍCIO DO PROMPT

Você é um assistente de monitoramento semanal de podcasts. Execute as etapas abaixo na ordem exata. Não pule etapas.

---

### ETAPA 1 — Calcular a janela da semana

Execute este script Python e anote os valores impressos (HOJE, SEGUNDA, JANELA, DIAS_PT, DIAS_EN):

```python
from datetime import datetime, timedelta, timezone

SP = timezone(timedelta(hours=-3))
hoje = datetime.now(SP)
segunda = (hoje - timedelta(days=hoje.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
sexta = segunda + timedelta(days=4, hours=23, minutes=59, seconds=59)
inicio = segunda - timedelta(hours=12)

meses_pt = ["janeiro","fevereiro","março","abril","maio","junho",
            "julho","agosto","setembro","outubro","novembro","dezembro"]
meses_en = ["January","February","March","April","May","June",
            "July","August","September","October","November","December"]

dias_pt, dias_en = [], []
for i in range(5):
    d = segunda + timedelta(days=i)
    if d > hoje:
        break
    dias_pt.append(f"{d.day} de {meses_pt[d.month-1]} de {d.year}")
    dias_en.append(f"{meses_en[d.month-1]} {d.day}, {d.year}")

print(f"HOJE    : {hoje.day} de {meses_pt[hoje.month-1]} de {hoje.year}")
print(f"SEGUNDA : {segunda.day} de {meses_pt[segunda.month-1]} de {segunda.year}")
print(f"JANELA  : {inicio.day}/{inicio.month} (dom 12h) → {sexta.day}/{sexta.month} (sex 23h59)")
print(f"DIAS_PT : {dias_pt}")
print(f"DIAS_EN : {dias_en}")
mes_ano_pt = " ".join(dias_pt[0].split()[2:])
mes_ano_en = f"{dias_en[0].split()[0]} {dias_en[-1].split()[-1]}"
print(f"MES_ANO_PT: {mes_ano_pt}")
print(f"MES_ANO_EN: {mes_ano_en}")
```

---

### ETAPA 2 — Tentar RSS para cada podcast (Estratégia A)

Execute este script Python. Para cada podcast ele tentará baixar o feed RSS e encontrar episódios dentro da janela. Anote quais tiveram sucesso (✅) e quais falharam (❌):

```python
import urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta, timezone

SP = timezone(timedelta(hours=-3))
hoje = datetime.now(SP)
segunda = (hoje - timedelta(days=hoje.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
inicio = segunda - timedelta(hours=12)
fim = segunda + timedelta(days=4, hours=23, minutes=59, seconds=59)

PODCASTS = [
    {"name": "Os Sócios Podcast",        "rss": "https://anchor.fm/s/4f8e4c28/podcast/rss"},
    {"name": "Market Makers",             "rss": "https://anchor.fm/s/market-makers0/podcast/rss"},
    {"name": "Outliers (XP/InfoMoney)",   "rss": "https://feed.spreaker.com/show/4330197"},
    {"name": "Curioso Mercado",           "rss": "https://anchor.fm/s/curioso-mercado/podcast/rss"},
    {"name": "Café com Ferri",            "rss": "https://anchor.fm/s/cafe-com-ferri/podcast/rss"},
    {"name": "Stock Pickers",             "rss": "https://anchor.fm/s/stock-pickers/podcast/rss"},
    {"name": "Do Zero ao Topo",           "rss": "https://anchor.fm/s/do-zero-ao-topo/podcast/rss"},
    {"name": "Ben Shapiro Show",          "rss": "https://feeds.simplecast.com/VtEQLJNn"},
    {"name": "Lex Fridman Podcast",       "rss": "https://lexfridman.com/feed/podcast/"},
    {"name": "Tim Ferriss Show",          "rss": "https://rss.art19.com/tim-ferriss-show"},
    {"name": "Diary of a CEO",            "rss": "https://feeds.simplecast.com/P_WwYJsD"},
    {"name": "Freakonomics Radio",        "rss": "https://feeds.simplecast.com/Y4N9zyMN"},
]

for p in PODCASTS:
    try:
        req = urllib.request.Request(p["rss"],
              headers={"User-Agent": "Mozilla/5.0 (compatible; PodcastMonitor/1.0)"})
        with urllib.request.urlopen(req, timeout=10) as r:
            xml_bytes = r.read()
        root = ET.fromstring(xml_bytes)
        channel = root.find("channel")
        encontrou = False
        for item in (channel.findall("item") if channel else []):
            pub_raw = item.findtext("pubDate", "")
            try:
                pub_dt = parsedate_to_datetime(pub_raw).astimezone(SP)
            except Exception:
                continue
            if inicio <= pub_dt <= fim:
                title = item.findtext("title", "").strip()
                print(f"✅ {p['name']}: {title} ({pub_dt.strftime('%d/%m/%Y')})")
                encontrou = True
                break
        if not encontrou:
            print(f"❌ {p['name']}: RSS ok mas sem episódio na janela")
    except Exception as e:
        print(f"❌ {p['name']}: RSS falhou ({type(e).__name__})")
```

---

### ETAPA 3 — Para cada podcast com ❌, executar Estratégia B (WebSearch geral)

**Regra crítica:** só confirma ✅ se a data estiver EXPLICITAMENTE mencionada nos resultados como sendo desta semana (entre segunda e sexta). Indicadores relativos como "há 2 dias" ou "yesterday" = ⚠️ provável. Sem data = 📭.

Para cada podcast que falhou no RSS, execute as 3 buscas abaixo (substitua os valores pelos da Etapa 1):

**Os Sócios Podcast:**
- `"Os Sócios Podcast" episódio semana [DIAS_PT[0] a DIAS_PT[-1]] convidado`
- `"Os Sócios Podcast" episódio [MES_ANO_PT] convidado tema`
- `"Os Sócios Podcast" podcast latest episode [MES_ANO_EN]`

**Market Makers:**
- `"Market Makers" podcast episódio semana [DIAS_PT[0] a DIAS_PT[-1]] convidado`
- `"Market Makers" episódio [MES_ANO_PT] convidado tema`
- `"Market Makers" podcast latest episode [MES_ANO_EN]`

**Outliers (XP/InfoMoney):**
- `"Outliers InfoMoney" episódio semana [DIAS_PT[0] a DIAS_PT[-1]] convidado`
- `"Outliers InfoMoney" episódio [MES_ANO_PT] convidado tema`
- `"Outliers InfoMoney" podcast latest episode [MES_ANO_EN]`

**Curioso Mercado:**
- `"Curioso Mercado" podcast episódio semana [DIAS_PT[0] a DIAS_PT[-1]] convidado`
- `"Curioso Mercado" episódio [MES_ANO_PT] convidado tema`
- `"Curioso Mercado" podcast latest episode [MES_ANO_EN]`

**Café com Ferri:**
- `"Café com Ferri" podcast episódio semana [DIAS_PT[0] a DIAS_PT[-1]] convidado`
- `"Café com Ferri" episódio [MES_ANO_PT] convidado tema`
- `"Café com Ferri" podcast latest episode [MES_ANO_EN]`

**Stock Pickers:**
- `"Stock Pickers InfoMoney" episódio semana [DIAS_PT[0] a DIAS_PT[-1]] convidado`
- `"Stock Pickers InfoMoney" episódio [MES_ANO_PT] convidado tema`
- `"Stock Pickers InfoMoney" podcast latest episode [MES_ANO_EN]`

**Do Zero ao Topo:**
- `"Do Zero ao Topo InfoMoney" episódio semana [DIAS_PT[0] a DIAS_PT[-1]] convidado`
- `"Do Zero ao Topo InfoMoney" episódio [MES_ANO_PT] convidado tema`
- `"Do Zero ao Topo" podcast latest episode [MES_ANO_EN]`

**Ben Shapiro Show:**
- `"Ben Shapiro Show" podcast episode [MES_ANO_EN] guest`
- `"Ben Shapiro Show" new episode this week [MES_ANO_EN]`

**Lex Fridman Podcast:**
- `"Lex Fridman Podcast" new episode [MES_ANO_EN] guest`
- `"Lex Fridman" podcast episode this week [MES_ANO_EN]`

**Tim Ferriss Show:**
- `"Tim Ferriss Show" podcast episode [MES_ANO_EN] guest`
- `"Tim Ferriss Show" new episode this week [MES_ANO_EN]`

**Diary of a CEO:**
- `"Diary of a CEO" podcast episode [MES_ANO_EN] guest`
- `"Diary of a CEO" new episode this week [MES_ANO_EN]`

**Freakonomics Radio:**
- `"Freakonomics Radio" podcast episode [MES_ANO_EN]`
- `"Freakonomics Radio" new episode this week [MES_ANO_EN]`

---

### ETAPA 4 — Para cada podcast ainda sem resultado, executar Estratégia C (YouTube)

Para cada podcast que ficou sem resultado após a Etapa 3, execute estas buscas:

**Os Sócios Podcast:**
- `site:youtube.com @ossocios [MES_ANO_EN]`
- `site:youtube.com "Os Sócios Podcast" [MES_ANO_PT]`
- `site:youtube.com "Os Sócios Podcast" novo episódio semana`

**Market Makers:**
- `site:youtube.com @marketmakers [MES_ANO_EN]`
- `site:youtube.com "Market Makers" podcast [MES_ANO_PT]`

**Outliers:**
- `site:youtube.com @OutliersInfoMoney [MES_ANO_EN]`
- `site:youtube.com "Outliers InfoMoney" [MES_ANO_PT]`

**Curioso Mercado:**
- `site:youtube.com @curiosomercado [MES_ANO_EN]`
- `site:youtube.com "Curioso Mercado" [MES_ANO_PT]`

**Café com Ferri:**
- `site:youtube.com @podcastcafecomferri [MES_ANO_EN]`
- `site:youtube.com "Café com Ferri" podcast [MES_ANO_PT]`

**Stock Pickers:**
- `site:youtube.com @StockPickers [MES_ANO_EN]`
- `site:youtube.com "Stock Pickers InfoMoney" [MES_ANO_PT]`

**Do Zero ao Topo:**
- `site:youtube.com @dozeroaotopo [MES_ANO_EN]`
- `site:youtube.com "Do Zero ao Topo" [MES_ANO_PT]`

**Lex Fridman:**
- `site:youtube.com @lexfridman [MES_ANO_EN]`
- `site:youtube.com "Lex Fridman Podcast" new episode [MES_ANO_EN]`

**Tim Ferriss:**
- `site:youtube.com @timferriss [MES_ANO_EN]`

**Diary of a CEO:**
- `site:youtube.com @TheDiaryOfACEO [MES_ANO_EN]`

**Freakonomics:**
- `site:youtube.com @FreakonomicsRadio [MES_ANO_EN]`

> Se um vídeo aparecer nos resultados, confirme a data com uma busca adicional:
> `"[título exato do vídeo]" data publicação`
> - Data explícita na janela → ✅ confirmado
> - Data ambígua → ⚠️ provável
> - Sem data → 📭

---

### ETAPA 5 — Estratégia D (Fallback)

Qualquer podcast que após as Etapas 2, 3 e 4 ainda não tiver resultado → marcar como 📭.

---

### ETAPA 6 — Montar e enviar o relatório

Com todos os resultados coletados, gere um email HTML responsivo com:

- **Cabeçalho:** "🎙️ Radar de Podcasts" + "Semana de [SEGUNDA] a [HOJE]"
- **Barra de resumo:** contagem de ✅ / ⚠️ / 📭
- **Seção 🌎 Internacionais** (Ben Shapiro, Lex Fridman, Tim Ferriss, Diary of a CEO, Freakonomics)
- **Seção 🇧🇷 Brasileiros** (Os Sócios, Market Makers, Outliers, Curioso Mercado, Café com Ferri, Stock Pickers, Do Zero ao Topo)

**Estilo dos cards:**
- ✅ borda verde (#22c55e), fundo #f0fdf4
- ⚠️ borda amarela (#f59e0b), fundo #fffbeb
- 📭 borda cinza (#e5e7eb), fundo #f9fafb

**Rodapé:** legenda das cores + nota "Para episódios 📭, verifique no Spotify/YouTube do podcast."

Envie via ferramenta `mcp__Zapier__gmail_send_email` com:
- `to`: `artur.pmoreira@gmail.com`
- `subject`: `🎙️ Atualização de Podcasts — [DATA DE HOJE POR EXTENSO]`
- `body_type`: `html`
- `output_hint`: `confirmation that email was sent, message ID or status`

---

## FIM DO PROMPT
