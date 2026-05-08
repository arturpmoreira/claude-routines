#!/usr/bin/env python3
"""
podcast_monitor.py — Rotina semanal de monitoramento de podcasts
Executa toda sexta-feira pelo Claude Code.

Cascata por podcast:
  A. RSS feed  → extrai episódio com data explícita na janela
  B. WebSearch → busca geral "[nome] podcast episódio semana <datas>"
  C. YouTube   → busca site:youtube.com "[nome]" <mês ano>
  D. Fallback  → marca como 📭 (sem episódio confirmado)

Regra crítica: só confirma ✅ se a data estiver EXPLICITAMENTE dentro da janela
(segunda 00h00 − 12h até sexta 23h59, fuso São Paulo UTC-3).
Sem data explícita → ⚠️ provável ou 📭 dependendo da evidência.
"""

import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta, timezone

# ─── Configuração de fuso e janela ────────────────────────────────────────────

SP = timezone(timedelta(hours=-3))

def calcular_janela():
    hoje = datetime.now(SP)
    segunda = (hoje - timedelta(days=hoje.weekday())).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    sexta = segunda + timedelta(days=4, hours=23, minutes=59, seconds=59)
    inicio = segunda - timedelta(hours=12)   # domingo ao meio-dia
    return inicio, sexta, segunda, hoje

def fmt_data_pt(dt):
    meses = ["janeiro","fevereiro","março","abril","maio","junho",
             "julho","agosto","setembro","outubro","novembro","dezembro"]
    return f"{dt.day} de {meses[dt.month-1]} de {dt.year}"

# ─── Catálogo de podcasts ──────────────────────────────────────────────────────
# Campos:
#   rss          : URL do feed RSS
#   yt_channel   : handle do canal no YouTube (para busca C)
#   yt_keywords  : palavras-chave adicionais para refinar busca no YouTube
#   search_name  : nome exato usado nas queries de busca

PODCASTS = [
    # ── Brasileiros ──────────────────────────────────────────────────────────
    {
        "id": "os_socios",
        "name": "Os Sócios Podcast",
        "flag": "🇧🇷",
        "rss": "https://anchor.fm/s/4f8e4c28/podcast/rss",
        "yt_channel": "@ossocios",
        "search_name": "Os Sócios Podcast",
    },
    {
        "id": "market_makers",
        "name": "Market Makers",
        "flag": "🇧🇷",
        "rss": "https://anchor.fm/s/market-makers0/podcast/rss",
        "yt_channel": "@marketmakers",
        "search_name": "Market Makers podcast",
    },
    {
        "id": "outliers",
        "name": "Outliers (XP/InfoMoney)",
        "flag": "🇧🇷",
        "rss": "https://feed.spreaker.com/show/4330197",
        "yt_channel": "@OutliersInfoMoney",
        "search_name": "Outliers InfoMoney",
    },
    {
        "id": "curioso_mercado",
        "name": "Curioso Mercado",
        "flag": "🇧🇷",
        "rss": "https://anchor.fm/s/curioso-mercado/podcast/rss",
        "yt_channel": "@curiosomercado",
        "search_name": "Curioso Mercado podcast",
    },
    {
        "id": "cafe_com_ferri",
        "name": "Café com Ferri",
        "flag": "🇧🇷",
        "rss": "https://anchor.fm/s/cafe-com-ferri/podcast/rss",
        "yt_channel": "@podcastcafecomferri",
        "search_name": "Café com Ferri podcast",
    },
    {
        "id": "stock_pickers",
        "name": "Stock Pickers (InfoMoney)",
        "flag": "🇧🇷",
        "rss": "https://anchor.fm/s/stock-pickers/podcast/rss",
        "yt_channel": "@StockPickers",
        "search_name": "Stock Pickers InfoMoney",
    },
    {
        "id": "do_zero_ao_topo",
        "name": "Do Zero ao Topo",
        "flag": "🇧🇷",
        "rss": "https://anchor.fm/s/do-zero-ao-topo/podcast/rss",
        "yt_channel": "@dozeroaotopo",
        "search_name": "Do Zero ao Topo InfoMoney",
    },
    # ── Internacionais ────────────────────────────────────────────────────────
    {
        "id": "ben_shapiro",
        "name": "The Ben Shapiro Show",
        "flag": "🌎",
        "rss": "https://feeds.simplecast.com/VtEQLJNn",
        "yt_channel": "@BenShapiro",
        "search_name": "Ben Shapiro Show podcast",
    },
    {
        "id": "lex_fridman",
        "name": "Lex Fridman Podcast",
        "flag": "🌎",
        "rss": "https://lexfridman.com/feed/podcast/",
        "yt_channel": "@lexfridman",
        "search_name": "Lex Fridman Podcast",
    },
    {
        "id": "tim_ferriss",
        "name": "The Tim Ferriss Show",
        "flag": "🌎",
        "rss": "https://rss.art19.com/tim-ferriss-show",
        "yt_channel": "@timferriss",
        "search_name": "Tim Ferriss Show podcast",
    },
    {
        "id": "diary_of_a_ceo",
        "name": "The Diary of a CEO",
        "flag": "🌎",
        "rss": "https://feeds.simplecast.com/P_WwYJsD",
        "yt_channel": "@TheDiaryOfACEO",
        "search_name": "Diary of a CEO podcast",
    },
    {
        "id": "freakonomics",
        "name": "Freakonomics Radio",
        "flag": "🌎",
        "rss": "https://feeds.simplecast.com/Y4N9zyMN",
        "yt_channel": "@FreakonomicsRadio",
        "search_name": "Freakonomics Radio podcast",
    },
]

# ─── Estratégia A: RSS ─────────────────────────────────────────────────────────

def _fetch_rss(url: str, timeout: int = 10) -> bytes | None:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; PodcastMonitor/1.0)"}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception:
        return None

def _parse_rss(xml_bytes: bytes, inicio: datetime, fim: datetime) -> dict | None:
    """Retorna o episódio mais recente dentro da janela, ou None."""
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return None

    ns = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd"}
    channel = root.find("channel")
    if channel is None:
        return None

    for item in channel.findall("item"):
        pub_raw = item.findtext("pubDate", "")
        try:
            pub_dt = parsedate_to_datetime(pub_raw).astimezone(SP)
        except Exception:
            continue

        if not (inicio <= pub_dt <= fim):
            continue

        title = item.findtext("title", "").strip()
        summary = (
            item.findtext("itunes:summary", "", ns)
            or item.findtext("description", "")
        ).strip()[:200]

        return {
            "strategy": "A_RSS",
            "status": "confirmed",
            "title": title,
            "summary": summary,
            "date": pub_dt,
            "date_str": fmt_data_pt(pub_dt),
        }
    return None

def try_rss(podcast: dict, inicio: datetime, fim: datetime) -> dict | None:
    xml_bytes = _fetch_rss(podcast["rss"])
    if xml_bytes is None:
        return None
    return _parse_rss(xml_bytes, inicio, fim)

# ─── Estratégia B: WebSearch (geral) ──────────────────────────────────────────

def websearch_queries_B(podcast: dict, dias_pt: list[str], dias_en: list[str]) -> list[str]:
    """
    Retorna queries a executar no WebSearch para encontrar o episódio desta semana.
    O Claude deve executar estas queries com a ferramenta WebSearch e analisar
    se algum resultado contém data explícita dentro da janela.
    """
    nome = podcast["search_name"]
    semana_pt = f"{dias_pt[0].split()[0]} a {dias_pt[-1]}"   # ex: "4 a 8 de maio de 2026"
    mes_ano_pt = " ".join(dias_pt[0].split()[2:])            # ex: "maio de 2026"
    # "May 2026" — pega mês do primeiro dia e ano do último
    mes_ano_en = f"{dias_en[0].split()[0]} {dias_en[-1].split()[-1]}"

    return [
        f'"{nome}" episódio semana {semana_pt} convidado',
        f'"{nome}" episódio {mes_ano_pt} convidado tema',
        f'"{nome}" podcast latest episode {mes_ano_en}',
    ]

# ─── Estratégia C: YouTube ─────────────────────────────────────────────────────

def websearch_queries_C(podcast: dict, dias_pt: list[str], dias_en: list[str]) -> list[str]:
    """
    Queries YouTube via WebSearch com operador site:youtube.com.
    Busca vídeos recentes do canal para identificar o episódio da semana.
    """
    nome = podcast["search_name"]
    canal = podcast["yt_channel"]
    mes_ano_pt = " ".join(dias_pt[0].split()[2:])                       # ex: "maio de 2026"
    mes_ano_en = f"{dias_en[0].split()[0]} {dias_en[-1].split()[-1]}"  # ex: "May 2026"

    return [
        # Busca no canal específico com mês/ano
        f'site:youtube.com {canal} {mes_ano_en}',
        # Busca pelo nome do podcast + mês
        f'site:youtube.com "{nome}" {mes_ano_pt}',
        # Busca de upload recente sem restrição de data
        f'site:youtube.com "{nome}" novo episódio semana',
    ]

# ─── Lógica de decisão pós-busca ──────────────────────────────────────────────

def avaliar_resultado_busca(titulo: str, descricao: str,
                            inicio: datetime, fim: datetime,
                            dias_pt: list[str], dias_en: list[str]) -> str:
    """
    Analisa o texto retornado pelo WebSearch.
    Retorna: 'confirmed' | 'probable' | 'not_found'
    """
    texto = (titulo + " " + descricao).lower()

    # Verifica menção explícita a datas da janela
    for d_pt in dias_pt:
        partes = d_pt.lower().split()  # ["4", "de", "maio", "de", "2026"]
        if partes[0] in texto and partes[2] in texto and partes[4] in texto:
            return "confirmed"
    for d_en in dias_en:
        partes = d_en.lower().split()  # ["may", "4,", "2026"]
        if len(partes) >= 2 and partes[0] in texto and partes[1].rstrip(",") in texto:
            return "confirmed"

    # Indicadores relativos recentes (mas sem data explícita)
    relative_recent = ["há 1 dia", "há 2 dias", "há 3 dias", "há 4 dias",
                       "1 day ago", "2 days ago", "3 days ago", "4 days ago",
                       "yesterday", "today", "ontem", "hoje"]
    if any(ind in texto for ind in relative_recent):
        return "probable"

    return "not_found"

# ─── Geração das queries para o Claude executar ───────────────────────────────

def gerar_plano_buscas(inicio: datetime, fim: datetime,
                       segunda: datetime, hoje: datetime) -> None:
    """
    Imprime o plano completo de buscas que o Claude deve executar
    para os podcasts cujo RSS falhou.
    """
    dias_pt, dias_en = _gerar_listas_datas(segunda, hoje)

    print("=" * 70)
    print("PODCAST MONITOR — PLANO DE BUSCAS")
    print(f"Janela: {fmt_data_pt(segunda)} a {fmt_data_pt(fim)}")
    print("=" * 70)

    for p in PODCASTS:
        print(f"\n{'─'*60}")
        print(f"[{p['flag']}] {p['name']}")
        print(f"  RSS: {p['rss']}")

        resultado_rss = try_rss(p, inicio, fim)
        if resultado_rss:
            print(f"  ✅ RSS OK: {resultado_rss['title']} ({resultado_rss['date_str']})")
            continue

        print("  ❌ RSS falhou → Estratégia B (WebSearch geral):")
        for q in websearch_queries_B(p, dias_pt, dias_en):
            print(f"     WebSearch: {q}")

        print("  Se B falhar → Estratégia C (YouTube):")
        for q in websearch_queries_C(p, dias_pt, dias_en):
            print(f"     WebSearch: {q}")

        print("  Se C falhar → 📭 marcar como não encontrado")

def _gerar_listas_datas(segunda: datetime, hoje: datetime):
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
    return dias_pt, dias_en

# ─── Montagem do relatório HTML ────────────────────────────────────────────────

STATUS_ICON = {
    "confirmed": "✅",
    "probable":  "⚠️",
    "not_found": "📭",
}
STATUS_CSS = {
    "confirmed": "confirmed",
    "probable":  "probable",
    "not_found": "missing",
}

def build_html_report(results: list[dict], segunda: datetime, hoje: datetime) -> str:
    """
    results: lista de dicts com campos:
      podcast  : dict do catálogo
      status   : 'confirmed' | 'probable' | 'not_found'
      title    : título do episódio (ou "")
      summary  : resumo/convidado (ou "")
      date_str : string da data (ou "")
      strategy : 'A_RSS' | 'B_WEB' | 'C_YT' | 'D_FALLBACK'
    """
    n_conf = sum(1 for r in results if r["status"] == "confirmed")
    n_prob = sum(1 for r in results if r["status"] == "probable")
    n_miss = sum(1 for r in results if r["status"] == "not_found")

    data_hoje = fmt_data_pt(hoje)
    semana = f"{segunda.day}/{segunda.month} a {hoje.day}/{hoje.month}/{hoje.year}"

    cards_int = ""
    cards_br  = ""

    for r in results:
        p = r["podcast"]
        icon = STATUS_ICON[r["status"]]
        css  = STATUS_CSS[r["status"]]
        strat_label = {
            "A_RSS": "via RSS", "B_WEB": "via WebSearch",
            "C_YT": "via YouTube", "D_FALLBACK": "",
        }.get(r["strategy"], "")

        date_html = ""
        if r.get("date_str"):
            css_dt = "probable" if r["status"] == "probable" else ""
            date_html = f'<span class="date-tag {css_dt}">{r["date_str"]}</span>'

        if r["status"] == "not_found":
            detail = r.get("summary") or "Episódio não encontrado nesta semana. Feed RSS bloqueado; conteúdo recente ainda não indexado."
        else:
            title_html = f"<strong>{r['title']}</strong><br>" if r.get("title") else ""
            detail = f"{title_html}{r.get('summary','')}"
            if strat_label:
                detail += f' <span style="color:#aaa;font-size:11px">({strat_label})</span>'

        card = f"""
  <div class="card {css}">
    <div class="card-header">
      <span class="badge">{icon}</span>
      <span class="podcast-name">{p['name']}</span>
    </div>
    <div class="episode-info">{detail}</div>
    {date_html}
  </div>"""

        if p["flag"] == "🇧🇷":
            cards_br += card
        else:
            cards_int += card

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;background:#f5f5f5;margin:0;padding:20px;color:#333}}
  .container{{max-width:680px;margin:0 auto;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.08)}}
  .header{{background:linear-gradient(135deg,#1a1a2e,#16213e);color:#fff;padding:28px 32px}}
  .header h1{{margin:0;font-size:22px;font-weight:700}}
  .header p{{margin:6px 0 0;font-size:14px;opacity:.75}}
  .summary-bar{{display:flex;gap:16px;padding:14px 24px;background:#f8fafc;border-bottom:1px solid #eee;font-size:13px}}
  .section-title{{font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#888;padding:20px 24px 8px}}
  .card{{margin:0 16px 10px;border-radius:10px;border-left:4px solid;padding:14px 16px}}
  .card.confirmed{{border-color:#22c55e;background:#f0fdf4}}
  .card.probable{{border-color:#f59e0b;background:#fffbeb}}
  .card.missing{{border-color:#e5e7eb;background:#f9fafb}}
  .card-header{{display:flex;align-items:center;gap:8px;margin-bottom:4px}}
  .podcast-name{{font-size:15px;font-weight:700;color:#111}}
  .episode-info{{font-size:13px;color:#555;line-height:1.5}}
  .episode-info strong{{color:#222}}
  .date-tag{{display:inline-block;font-size:11px;font-weight:600;background:#e0e7ff;color:#4338ca;border-radius:4px;padding:1px 7px;margin-top:5px}}
  .date-tag.probable{{background:#fef3c7;color:#92400e}}
  .legend{{margin:16px 24px;padding:12px 16px;background:#f3f4f6;border-radius:8px;font-size:12px;color:#666;line-height:1.8}}
  .footer{{padding:18px 24px;text-align:center;font-size:12px;color:#aaa;border-top:1px solid #eee}}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>🎙️ Radar de Podcasts</h1>
    <p>Semana de {semana} &nbsp;|&nbsp; Gerado em {data_hoje}</p>
  </div>
  <div class="summary-bar">
    <div>✅ <strong>{n_conf}</strong> confirmados</div>
    <div>⚠️ <strong>{n_prob}</strong> prováveis</div>
    <div>📭 <strong>{n_miss}</strong> sem episódio confirmado</div>
  </div>
  <div class="section-title">🌎 Internacionais</div>
  {cards_int}
  <div class="section-title">🇧🇷 Brasileiros</div>
  {cards_br}
  <div class="legend">
    ✅ Data explícita confirmada na janela &nbsp;|&nbsp;
    ⚠️ Provável (evidência sem data explícita) &nbsp;|&nbsp;
    📭 Não encontrado (feed bloqueado ou conteúdo não indexado)
  </div>
  <div class="footer">
    Cascata: RSS → WebSearch → YouTube → Fallback<br>
    Para episódios 📭, verifique diretamente no Spotify / YouTube do podcast.
  </div>
</div>
</body>
</html>"""

# ─── Ponto de entrada ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    inicio, fim, segunda, hoje = calcular_janela()
    dias_pt, dias_en = _gerar_listas_datas(segunda, hoje)

    print(f"HOJE     : {fmt_data_pt(hoje)}")
    print(f"SEGUNDA  : {fmt_data_pt(segunda)}")
    print(f"JANELA   : {fmt_data_pt(inicio)} → {fmt_data_pt(fim)}")
    print(f"DIAS_PT  : {dias_pt}")
    print(f"DIAS_EN  : {dias_en}")
    print()

    # Tenta RSS para todos os podcasts e imprime plano de buscas para os que falharem
    gerar_plano_buscas(inicio, fim, segunda, hoje)
