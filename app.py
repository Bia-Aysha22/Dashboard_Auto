"""
Dashboard Automático
--------------------
Arraste uma planilha (.csv, .xls ou .xlsx) e o painel é montado sozinho:
indicadores, gráficos, filtros e tabela — tudo rodando no seu computador.
"""

import csv
import html
import io
import warnings
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit import runtime

# Se o arquivo foi aberto com "python app.py" (ex.: botão ▶ do VS Code),
# reinicia automaticamente com "streamlit run", que é o jeito certo de abrir o painel.
if __name__ == "__main__" and not runtime.exists():
    import sys
    from streamlit.web import cli as stcli

    sys.argv = [
        "streamlit", "run", __file__,
        "--browser.gatherUsageStats", "false",
        "--client.toolbarMode", "minimal",
        "--theme.base", "light",
        "--theme.primaryColor", "#1E88E5",
        "--theme.backgroundColor", "#F5F7FB",
        "--theme.secondaryBackgroundColor", "#FFFFFF",
        "--theme.textColor", "#0F172A",
    ]
    sys.exit(stcli.main())

# ==========================================================
# 1. CONFIGURAÇÃO GERAL
# ==========================================================
st.set_page_config(
    page_title="Dashboard Automático",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

AZUL, VERDE, AMARELO = "#1E88E5", "#43A047", "#FDD835"
AZUL_CLARO, VERDE_CLARO = "#BBDEFB", "#C8E6C9"
CINZA_OUTROS = "#CBD5E1"
PALETA = [AZUL, VERDE, AMARELO, "#90CAF9", "#A5D6A7", "#FFF59D",
          "#1565C0", "#2E7D32", "#F9A825", "#64B5F6"]
TINTA, TINTA_SUAVE, GRADE = "#0F172A", "#64748B", "#EEF2F7"
FONTE = '"Plus Jakarta Sans", "Inter", "Segoe UI", system-ui, sans-serif'
CONFIG_GRAFICO = {"displayModeBar": False, "displaylogo": False}


# ==========================================================
# 2. ESTILO (CSS INJETADO)
# ==========================================================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root{
  --azul:#1E88E5; --verde:#43A047; --amarelo:#FDD835;
  --tinta:#0F172A; --suave:#64748B; --borda:#E8EDF4;
  --fundo:#F5F7FB; --card:#FFFFFF; --raio:20px;
  --sombra:0 1px 2px rgba(16,24,40,.04), 0 8px 24px -6px rgba(16,24,40,.08);
  --sombra-hover:0 2px 4px rgba(16,24,40,.05), 0 18px 36px -10px rgba(30,136,229,.22);
}

/* ---------- Base ---------- */
html, body, .stApp, .stMarkdown, p, h1, h2, h3, h4, h5, h6, label, li,
input, textarea, button, td, th {
  font-family: "Plus Jakarta Sans", "Inter", "Segoe UI", system-ui, sans-serif !important;
}
.stApp{
  background:
    radial-gradient(900px 420px at 0% -10%, rgba(30,136,229,.08), transparent 60%),
    radial-gradient(700px 380px at 100% 0%, rgba(67,160,71,.07), transparent 60%),
    radial-gradient(600px 300px at 60% -20%, rgba(253,216,53,.10), transparent 60%),
    var(--fundo);
  color: var(--tinta);
}
.block-container{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1400px; }
header[data-testid="stHeader"]{ background: transparent; }
#MainMenu, footer, .stDeployButton, [data-testid="stAppDeployButton"]{ display:none !important; }

@keyframes sobe { from{opacity:0; transform:translateY(14px);} to{opacity:1; transform:none;} }
@keyframes pulsa { 0%{box-shadow:0 0 0 0 rgba(67,160,71,.55);} 70%{box-shadow:0 0 0 8px rgba(67,160,71,0);} 100%{box-shadow:0 0 0 0 rgba(67,160,71,0);} }
@keyframes flutua { 0%,100%{transform:translateY(0);} 50%{transform:translateY(-6px);} }

/* ---------- Barra lateral ---------- */
section[data-testid="stSidebar"]{ background:#FFFFFF; border-right:1px solid var(--borda); }
section[data-testid="stSidebar"] .block-container{ padding-top:1.5rem; }
.marca{ display:flex; align-items:center; gap:10px; margin-bottom:18px; }
.marca-logo{ width:36px; height:36px; border-radius:11px; display:grid; place-items:center;
  background:linear-gradient(135deg, var(--azul), var(--verde)); color:#fff; box-shadow:0 6px 16px -6px rgba(30,136,229,.6); }
.marca-logo svg{ width:18px; height:18px; }
.marca-nome{ font-weight:800; font-size:15px; letter-spacing:-.01em; color:var(--tinta); line-height:1.1; }
.marca-sub{ font-size:12px; color:var(--suave); }
.arquivo-chip{ display:flex; gap:10px; align-items:center; padding:12px; border-radius:14px;
  background:#F8FAFC; border:1px solid var(--borda); margin-bottom:10px; }
.arquivo-chip .ico{ width:32px; height:32px; border-radius:9px; background:#E8F5E9; color:var(--verde);
  display:grid; place-items:center; flex-shrink:0; }
.arquivo-chip .ico svg{ width:16px; height:16px; }
.arquivo-chip .nome{ font-weight:700; font-size:13px; color:var(--tinta); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.arquivo-chip .meta{ font-size:11.5px; color:var(--suave); }
.lateral-titulo{ font-size:11.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase;
  color:var(--suave); margin:22px 0 6px; }

/* ---------- Widgets ---------- */
.stButton > button, .stDownloadButton > button{
  border-radius:12px; border:1px solid var(--borda); background:#fff; color:var(--tinta);
  font-weight:600; transition:all .2s ease; box-shadow:0 1px 2px rgba(16,24,40,.04);
}
.stButton > button:hover, .stDownloadButton > button:hover{
  border-color:var(--azul); color:var(--azul); transform:translateY(-1px); box-shadow:0 6px 16px -8px rgba(30,136,229,.5);
}
span[data-baseweb="tag"]{ background:#E3F2FD !important; color:#1565C0 !important; border-radius:8px !important; }
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div{ border-radius:12px !important; }
[data-testid="stExpander"] details{ border-radius:14px; border-color:var(--borda); background:#fff; }

.stTabs [data-baseweb="tab-list"]{ gap:4px; background:#EAEFF5; padding:4px; border-radius:14px; width:fit-content; }
.stTabs [data-baseweb="tab"]{ border-radius:10px; padding:8px 18px; height:auto; background:transparent; }
.stTabs [aria-selected="true"]{ background:#fff; box-shadow:0 1px 3px rgba(16,24,40,.08); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{ display:none; }
[data-testid="stDataFrame"]{ border-radius:14px; overflow:hidden; border:1px solid var(--borda); }

/* ---------- Upload (área de arrastar) ---------- */
[data-testid="stFileUploaderDropzone"]{
  background:linear-gradient(180deg,#FFFFFF 0%,#F7FBFF 100%);
  border:2px dashed #90CAF9; border-radius:24px; padding:44px 24px;
  display:flex; flex-direction:column; align-items:center; justify-content:center; gap:14px; text-align:center;
  transition:all .25s ease; box-shadow:var(--sombra);
}
[data-testid="stFileUploaderDropzone"]:hover{ border-color:var(--azul); background:#F0F7FF; transform:translateY(-2px); box-shadow:var(--sombra-hover); }
[data-testid="stFileUploaderDropzoneInstructions"]{ display:flex; flex-direction:column; align-items:center; gap:6px; margin:0 !important; }
[data-testid="stFileUploaderDropzoneInstructions"] svg{ color:var(--azul); width:42px; height:42px; }
[data-testid="stFileUploaderDropzoneInstructions"] > div > span{ display:none; }
[data-testid="stFileUploaderDropzoneInstructions"] > div::before{
  content:"Arraste e solte sua planilha aqui"; display:block; font-weight:700; font-size:17px; color:var(--tinta); margin-bottom:4px;
}
[data-testid="stFileUploaderDropzone"] button{ border-radius:12px; background:var(--azul); color:#fff; border:none; padding:8px 20px; font-weight:600; }
[data-testid="stFileUploaderDropzone"] button:hover{ background:#1565C0; color:#fff; }

/* ---------- Boas-vindas ---------- */
.hero{ text-align:center; padding:56px 16px 28px; animation:sobe .7s ease both; }
.hero-badge{ display:inline-flex; align-items:center; gap:8px; padding:6px 14px 6px 10px; border-radius:999px;
  background:#fff; border:1px solid var(--borda); font-size:13px; font-weight:600; color:var(--suave); box-shadow:var(--sombra); }
.hero-badge i{ width:8px; height:8px; border-radius:50%; background:var(--verde); animation:pulsa 2s infinite; }
.hero h1{ font-size:clamp(2.2rem, 4.6vw, 3.7rem); font-weight:800; letter-spacing:-.035em; line-height:1.05;
  color:var(--tinta); margin:22px auto 14px; max-width:860px; padding:0; }
.hero h1 .grad{ background:linear-gradient(90deg, var(--azul) 0%, var(--verde) 55%, #F9A825 100%);
  -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero p{ font-size:1.12rem; color:var(--suave); max-width:620px; margin:0 auto; line-height:1.6; }

.passos{ display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:16px; margin:34px 0 10px; animation:sobe .9s ease both; }
.passo{ background:#fff; border:1px solid var(--borda); border-radius:var(--raio); padding:22px; box-shadow:var(--sombra);
  position:relative; }
.passo:hover{ box-shadow:var(--sombra-hover); }
.passo .num{ width:30px; height:30px; border-radius:9px; display:grid; place-items:center; font-weight:800; font-size:13px;
  background:var(--tint); color:var(--c-forte); }
.passo h4{ margin:14px 0 4px; font-size:16px; font-weight:700; color:var(--tinta); padding:0; }
.passo p{ margin:0; font-size:13.5px; color:var(--suave); line-height:1.5; }
.passo .mini{ height:58px; margin-top:18px; display:flex; align-items:flex-end; gap:6px; }
.mini-barra{ flex:1; border-radius:6px 6px 3px 3px; background:var(--c); opacity:.9; animation:flutua 4s ease-in-out infinite; }
.mini-chip{ padding:5px 10px; border-radius:999px; font-size:11.5px; font-weight:600; background:var(--tint); color:var(--c-forte); align-self:center; }
.mini-arquivo{ flex:1; height:100%; border:2px dashed var(--c); border-radius:12px; display:grid; place-items:center; color:var(--c-forte); font-size:12px; font-weight:600; }
.privacidade{ display:flex; align-items:center; justify-content:center; gap:8px; color:var(--suave); font-size:13px; margin-top:22px; }
.privacidade svg{ width:15px; height:15px; color:var(--verde); }

/* ---------- Cabeçalho do painel ---------- */
.topo{ display:flex; justify-content:space-between; align-items:flex-end; gap:24px; flex-wrap:wrap; margin-bottom:22px; animation:sobe .5s ease both; }
.eyebrow{ display:inline-flex; align-items:center; gap:8px; font-size:12px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--suave); }
.eyebrow i{ width:8px; height:8px; border-radius:50%; background:var(--verde); animation:pulsa 2s infinite; }
.titulo{ font-size:clamp(1.7rem, 3vw, 2.4rem) !important; font-weight:800 !important; letter-spacing:-.03em; color:var(--tinta); margin:6px 0 4px !important; padding:0 !important; line-height:1.1 !important; }
.subtitulo{ color:var(--suave); font-size:14px; margin:0; }
.chips{ display:flex; gap:8px; flex-wrap:wrap; }
.chip{ display:inline-flex; align-items:center; gap:6px; padding:7px 12px; border-radius:999px; background:#fff;
  border:1px solid var(--borda); font-size:12.5px; font-weight:600; color:var(--tinta); box-shadow:0 1px 2px rgba(16,24,40,.04); }
.chip i{ width:7px; height:7px; border-radius:50%; }

/* ---------- Cartões de métricas (bento) ---------- */
.bento{ display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:16px; margin-bottom:18px; animation:sobe .6s ease both; }
.kpi{ border:1px solid var(--borda); border-radius:var(--raio); padding:20px 22px;
  background:radial-gradient(170px circle at calc(100% + 20px) -40px, color-mix(in srgb, var(--c) 16%, transparent), transparent 70%), var(--card);
  box-shadow:var(--sombra); position:relative; }
.kpi:hover{ box-shadow:var(--sombra-hover); }
.kpi-topo{ display:flex; align-items:center; gap:10px; }
.kpi-icone{ width:34px; height:34px; border-radius:10px; display:grid; place-items:center; background:var(--tint); color:var(--c-forte); flex-shrink:0; }
.kpi-icone svg{ width:17px; height:17px; }
.kpi-rotulo{ font-size:12px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:var(--suave);
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.kpi-valor{ font-size:34px; font-weight:800; letter-spacing:-.03em; color:var(--tinta); margin:14px 0 6px;
  font-variant-numeric:tabular-nums; line-height:1.05; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.kpi-valor.texto{ font-size:22px; margin:18px 0 10px; }
.kpi-rodape{ font-size:12.5px; color:var(--suave); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.kpi-rodape b{ color:var(--tinta); }
.kpi-trilho{ height:6px; background:#EEF2F7; border-radius:99px; margin-top:14px; overflow:hidden; }
.kpi-trilho span{ display:block; height:100%; border-radius:99px; background:var(--c); }

.cor-azul{ --c:#1E88E5; --c-forte:#1565C0; --tint:#E3F2FD; }
.cor-verde{ --c:#43A047; --c-forte:#2E7D32; --tint:#E8F5E9; }
.cor-amarelo{ --c:#FDD835; --c-forte:#B88A00; --tint:#FFF8D6; }

/* ---------- Cartões de gráficos ---------- */
[class*="st-key-card"]{ background:var(--card); border:1px solid var(--borda); border-radius:var(--raio);
  padding:20px 22px 10px; box-shadow:var(--sombra); transition:box-shadow .25s ease; animation:sobe .7s ease both; }
[class*="st-key-card"]:hover{ box-shadow:var(--sombra-hover); }
.card-cab{ display:flex; justify-content:space-between; align-items:flex-start; gap:12px; }
.card-titulo{ font-size:16px; font-weight:700; color:var(--tinta); letter-spacing:-.01em; }
.card-sub{ font-size:13px; color:var(--suave); margin-top:2px; line-height:1.45; }
.card-sub b{ color:var(--tinta); }
.tag{ display:inline-flex; align-items:center; gap:6px; padding:5px 10px; border-radius:999px; background:#F1F5F9;
  font-size:11.5px; font-weight:600; color:var(--suave); white-space:nowrap; }
.tag i{ width:7px; height:7px; border-radius:50%; }
.estatisticas{ display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:10px; margin:2px 0 10px; }
.estatistica{ background:#F8FAFC; border:1px solid var(--borda); border-radius:12px; padding:10px 12px; }
.estatistica span{ display:block; font-size:11px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:var(--suave); }
.estatistica b{ font-size:16px; font-weight:800; color:var(--tinta); font-variant-numeric:tabular-nums; }
.vazio{ padding:48px 12px; text-align:center; color:var(--suave); font-size:14px; }

@media (max-width: 1100px){ .bento{ grid-template-columns:repeat(2, minmax(0,1fr)); } }
@media (max-width: 720px){ .bento, .passos{ grid-template-columns:1fr; } .estatisticas{ grid-template-columns:repeat(2, minmax(0,1fr)); } }

/* =========================================================
   ANIMAÇÕES INTERATIVAS (controladas pelo JS do FX_JS)
   ========================================================= */

/* Spotlight que segue o mouse + borda luminosa (estilo 21st.dev) */
.kpi, .passo, .estatistica, [class*="st-key-card"], [data-testid="stFileUploaderDropzone"]{ position:relative; isolation:isolate; }
.kpi::before, .passo::before, .estatistica::before, [class*="st-key-card"]::before, [data-testid="stFileUploaderDropzone"]::before{
  content:""; position:absolute; inset:0; border-radius:inherit; pointer-events:none; z-index:0;
  background:radial-gradient(380px circle at var(--mx, 50%) var(--my, 50%), rgba(30,136,229,.09), transparent 45%);
  opacity:0; transition:opacity .35s ease;
}
.kpi::after, .passo::after, [class*="st-key-card"]::after, [data-testid="stFileUploaderDropzone"]::after{
  content:""; position:absolute; inset:-1px; border-radius:inherit; padding:1.5px; pointer-events:none; z-index:2;
  background:radial-gradient(240px circle at var(--mx, 50%) var(--my, 50%), rgba(30,136,229,.95), rgba(67,160,71,.65) 35%, rgba(253,216,53,.4) 55%, transparent 72%);
  -webkit-mask:linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite:xor;
  mask:linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0);
  opacity:0; transition:opacity .35s ease;
}
.fx-ativo::before, .fx-ativo::after{ opacity:1 !important; }
.kpi > *, .passo > *, .estatistica > *, [class*="st-key-card"] > *{ position:relative; z-index:1; }

/* Inclinação 3D */
.kpi, .passo{ transform-style:preserve-3d; will-change:transform;
  transition:transform .55s cubic-bezier(.2,.8,.2,1), box-shadow .3s ease; }
.fx-tilt{ transition:transform .12s ease-out, box-shadow .3s ease; }
.kpi .kpi-valor, .passo h4{ transform:translateZ(18px); }
.kpi .kpi-icone, .passo .num{ transform:translateZ(28px); transition:transform .3s ease; }
.fx-ativo .kpi-icone, .fx-ativo .num{ transform:translateZ(28px) scale(1.12) rotate(-6deg); }

/* Barra de progresso dos KPIs enchendo */
@keyframes enche{ from{ transform:scaleX(0); } }
.kpi-trilho span{ transform-origin:left; animation:enche 1.3s cubic-bezier(.2,.8,.2,1) .25s both; }

/* Entrada em cascata dos cartões */
.bento .kpi{ animation:sobe .7s cubic-bezier(.2,.8,.2,1) both; }
.bento .kpi:nth-child(2){ animation-delay:.08s; } .bento .kpi:nth-child(3){ animation-delay:.16s; } .bento .kpi:nth-child(4){ animation-delay:.24s; }

/* Título da tela inicial: palavras surgindo + brilho no degradê */
@keyframes revela{ from{ opacity:0; transform:translateY(28px) rotate(3deg); filter:blur(8px); } }
@keyframes brilho{ to{ background-position:200% center; } }
.hero h1 .palavra{ display:inline-block; animation:revela .9s cubic-bezier(.2,.8,.2,1) both; animation-delay:calc(var(--i) * 75ms); }
.hero h1 .grad{ background:linear-gradient(90deg, #1E88E5, #43A047, #F9A825, #43A047, #1E88E5); background-size:200% auto;
  -webkit-background-clip:text; background-clip:text; color:transparent;
  animation:revela .9s cubic-bezier(.2,.8,.2,1) both, brilho 6s linear infinite; animation-delay:calc(var(--i) * 75ms), 0s; }
.hero p{ animation:sobe .9s ease .55s both; }

/* Aurora que segue o mouse (tela inicial) */
#fx-aurora{ position:fixed; left:0; top:0; width:620px; height:620px; margin:-310px 0 0 -310px; border-radius:50%;
  pointer-events:none; z-index:0; opacity:0; transition:opacity .6s ease; filter:blur(40px);
  background:radial-gradient(circle at 35% 35%, rgba(30,136,229,.22), transparent 55%),
             radial-gradient(circle at 70% 60%, rgba(67,160,71,.18), transparent 55%),
             radial-gradient(circle at 45% 80%, rgba(253,216,53,.20), transparent 55%); }
.stApp .block-container{ position:relative; z-index:1; }

/* Botão de upload "magnético" */
[data-testid="stFileUploaderDropzone"] button{ transition:transform .25s cubic-bezier(.2,.8,.2,1), background .2s ease; position:relative; z-index:3; }

/* Mini-gráficos da tela inicial dançam no hover */
@keyframes equaliza{ 0%{ transform:scaleY(.45); } 100%{ transform:scaleY(1.08); } }
.mini-barra{ transform-origin:bottom; }
.passo.fx-ativo .mini-barra{ animation:equaliza .55s ease-in-out infinite alternate; }
.passo.fx-ativo .mini-barra:nth-child(2){ animation-delay:.12s; } .passo.fx-ativo .mini-barra:nth-child(3){ animation-delay:.24s; }
.passo.fx-ativo .mini-barra:nth-child(4){ animation-delay:.36s; } .passo.fx-ativo .mini-barra:nth-child(5){ animation-delay:.48s; }
.mini-chip{ transition:transform .3s cubic-bezier(.2,.8,.2,1); }
.passo.fx-ativo .mini-chip:nth-child(1){ transform:translateY(-6px) rotate(-4deg); }
.passo.fx-ativo .mini-chip:nth-child(3){ transform:translateY(-4px) rotate(4deg); }
.mini-arquivo{ transition:all .3s ease; }
.passo.fx-ativo .mini-arquivo{ background:#E3F2FD; transform:scale(1.03); }

/* Gráficos: barras crescendo e rosca girando ao aparecer */
@keyframes cresceY{ from{ transform:scaleY(0); } }
@keyframes cresceX{ from{ transform:scaleX(0); } }
@keyframes gira{ from{ transform:rotate(-90deg) scale(.6); opacity:0; } }
@keyframes desenha{ from{ clip-path:inset(0 100% 0 0); } to{ clip-path:inset(0 0 0 0); } }
.st-key-g_pico .bars path{ transform-box:fill-box; transform-origin:50% 100%; animation:cresceY .9s cubic-bezier(.2,.8,.2,1) both; }
.st-key-g_ranking .bars path, .st-key-g_media .bars path, .st-key-g_composicao .bars path{
  transform-box:fill-box; transform-origin:0 50%; animation:cresceX .9s cubic-bezier(.2,.8,.2,1) both; }
.st-key-g_rosca .pielayer{ transform-box:fill-box; transform-origin:center; animation:gira 1.1s cubic-bezier(.2,.8,.2,1) both; }
.st-key-g_tempo .scatterlayer{ animation:desenha 1.4s cubic-bezier(.4,0,.2,1) both; }
/*ATRASOS_BARRAS*/

/* Fade nos demais gráficos ao passar o mouse sobre um ponto (foco) */
.js-plotly-plot .bars .point path{ transition:opacity .2s ease, filter .2s ease; }
.js-plotly-plot .bars .point:hover path{ filter:brightness(1.08) saturate(1.15); }

/* Esconde o bloco técnico que carrega o JS */
[data-testid="stElementContainer"]:has(#fx-motor){ display:none; }

@media (prefers-reduced-motion: reduce){
  *, *::before, *::after{ animation:none !important; transition:none !important; }
}
</style>
"""

# Atraso em cascata para as barras dos gráficos (uma barra depois da outra)
CSS = CSS.replace("/*ATRASOS_BARRAS*/", "\n".join(
    f".bars .point:nth-child({i}) path{{ animation-delay:{(i - 1) * 0.035:.3f}s; }}" for i in range(2, 41)
))

# ==========================================================
# 2b. MOTOR DE ANIMAÇÕES (JavaScript)
# ==========================================================
FX_JS = """
<div id="fx-motor"></div>
<script>
(() => {
  const w = window;
  if (w.__dashFx) return;           // instala só uma vez, mesmo com os reruns do Streamlit
  w.__dashFx = true;
  const doc = document;
  const calmo = w.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const SPOT = '.kpi, .passo, .estatistica, [class*="st-key-card"], [data-testid="stFileUploaderDropzone"]';
  const TILT = '.kpi, .passo';
  const MAX_GRAUS = 7;
  let atual = null;

  function solta(el) {
    el.classList.remove('fx-ativo', 'fx-tilt');
    if (el.matches(TILT)) el.style.transform = '';
    const botao = el.matches('[data-testid="stFileUploaderDropzone"]') && el.querySelector('button');
    if (botao) botao.style.transform = '';
  }

  // ---- Spotlight, borda luminosa, inclinação 3D e botão magnético ----
  doc.addEventListener('pointermove', (e) => {
    const el = e.target.closest && e.target.closest(SPOT);
    if (atual && atual !== el) solta(atual);
    atual = el;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const x = e.clientX - r.left, y = e.clientY - r.top;
    el.style.setProperty('--mx', x + 'px');
    el.style.setProperty('--my', y + 'px');
    el.classList.add('fx-ativo');
    if (calmo) return;

    if (el.matches(TILT)) {
      const rx = ((y / r.height) - 0.5) * -2 * MAX_GRAUS;
      const ry = ((x / r.width) - 0.5) * 2 * MAX_GRAUS;
      el.classList.add('fx-tilt');
      el.style.transform = `perspective(900px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateY(-4px)`;
    }
    if (el.matches('[data-testid="stFileUploaderDropzone"]')) {
      const botao = el.querySelector('button');
      if (botao) {
        const b = botao.getBoundingClientRect();
        const dx = e.clientX - (b.left + b.width / 2), dy = e.clientY - (b.top + b.height / 2);
        botao.style.transform = `translate(${(dx * 0.12).toFixed(1)}px, ${(dy * 0.18).toFixed(1)}px)`;
      }
    }
  }, { passive: true });
  doc.documentElement.addEventListener('pointerleave', () => { if (atual) solta(atual); atual = null; });

  // ---- Aurora que segue o mouse (somente na tela inicial) ----
  const aurora = doc.createElement('div');
  aurora.id = 'fx-aurora';
  doc.body.appendChild(aurora);
  let ax = w.innerWidth / 2, ay = w.innerHeight / 3, mx = ax, my = ay;
  doc.addEventListener('pointermove', (e) => { mx = e.clientX; my = e.clientY; }, { passive: true });
  (function anima() {
    const naInicial = !!doc.querySelector('.hero');
    aurora.style.opacity = naInicial && !calmo ? '1' : '0';
    if (naInicial) {
      ax += (mx - ax) * 0.06; ay += (my - ay) * 0.06;   // segue com suavidade (lerp)
      aurora.style.transform = `translate(${ax}px, ${ay}px)`;
    }
    requestAnimationFrame(anima);
  })();

  // ---- Números que "contam" até o valor final ----
  function formata(v, casas, sufixo) {
    return v.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas }) + sufixo;
  }
  function conta(el) {
    const alvo = parseFloat(el.dataset.alvo);
    if (isNaN(alvo) || el.dataset.ok === el.dataset.alvo) return;
    el.dataset.ok = el.dataset.alvo;
    const casas = parseInt(el.dataset.casas || '0', 10), sufixo = el.dataset.sufixo || '';
    if (calmo) { el.textContent = formata(alvo, casas, sufixo); return; }
    const t0 = performance.now(), dur = 1200;
    (function passo(t) {
      const p = Math.min(1, (t - t0) / dur), suave = 1 - Math.pow(1 - p, 4);
      el.textContent = formata(alvo * suave, casas, sufixo);
      if (p < 1) requestAnimationFrame(passo);
    })(t0);
  }
  let agendado = false;
  new MutationObserver(() => {
    if (agendado) return;
    agendado = true;
    requestAnimationFrame(() => { agendado = false; doc.querySelectorAll('[data-alvo]').forEach(conta); });
  }).observe(doc.body, { childList: true, subtree: true });
  doc.querySelectorAll('[data-alvo]').forEach(conta);
})();
</script>
"""

# Esconde a barra lateral apenas na tela de boas-vindas
CSS_SEM_LATERAL = """
<style>
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"]{ display:none !important; }
</style>
"""

ICONES = {
    "linhas": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/>',
    "check": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "tendencia": '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>',
    "estrela": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "grafico": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    "arquivo": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>',
    "cadeado": '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
}


def icone(nome: str) -> str:
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONES[nome]}</svg>')


def esc(texto) -> str:
    return html.escape(str(texto))


def html_bloco(conteudo: str) -> None:
    """Renderiza HTML. Remove quebras de linha para o Markdown não interferir."""
    st.markdown(" ".join(linha.strip() for linha in conteudo.splitlines()), unsafe_allow_html=True)


# ==========================================================
# 3. UTILITÁRIOS DE FORMATAÇÃO
# ==========================================================
def fmt(valor, casas: int = 0) -> str:
    """Número no padrão brasileiro: 1.234,5"""
    if valor is None or (isinstance(valor, float) and np.isnan(valor)):
        return "–"
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def fmt_auto(valor) -> str:
    if valor is None or pd.isna(valor):
        return "–"
    v = float(valor)
    if abs(v) >= 1000 or float(v).is_integer():
        return fmt(v, 0)
    return fmt(v, 2 if abs(v) < 100 else 1)


def curto(texto, limite: int = 28) -> str:
    texto = str(texto)
    return texto if len(texto) <= limite else texto[: limite - 1] + "…"


def como_texto(serie: pd.Series) -> pd.Series:
    return serie.where(serie.notna(), "(vazio)").astype(str)


def agrupar_outros(serie: pd.Series, manter: int) -> pd.Series:
    texto = como_texto(serie)
    principais = texto.value_counts().head(manter).index
    return texto.where(texto.isin(principais), "Outros")


def estilizar(fig: go.Figure, altura: int = 340, legenda: bool = False) -> go.Figure:
    fig.update_layout(
        height=altura,
        margin=dict(l=4, r=12, t=28, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONTE, color=TINTA_SUAVE, size=12),
        colorway=PALETA,
        separators=",.",
        showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text="", font=dict(size=12)),
        hoverlabel=dict(bgcolor="white", bordercolor="#E2E8F0", font=dict(family=FONTE, color=TINTA, size=12)),
        bargap=0.28,
        barcornerradius=6,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=GRADE, ticks="", title_text="")
    fig.update_yaxes(gridcolor=GRADE, zeroline=False, linecolor="rgba(0,0,0,0)", ticks="", title_text="")
    return fig


def cabecalho_card(titulo: str, subtitulo_html: str = "", tag: str | None = None, cor: str = AZUL) -> None:
    tag_html = f'<span class="tag"><i style="background:{cor}"></i>{esc(curto(tag, 26))}</span>' if tag else ""
    html_bloco(
        f'<div class="card-cab"><div><div class="card-titulo">{esc(titulo)}</div>'
        f'<div class="card-sub">{subtitulo_html}</div></div>{tag_html}</div>'
    )


def card_vazio(mensagem: str) -> None:
    html_bloco(f'<div class="vazio">{esc(mensagem)}</div>')


# ==========================================================
# 4. LEITURA DO ARQUIVO
# ==========================================================
def nomes_unicos(colunas) -> list[str]:
    vistos, saida = {}, []
    for c in colunas:
        nome = str(c).strip() or "Coluna"
        if nome in vistos:
            vistos[nome] += 1
            nome = f"{nome} ({vistos[nome]})"
        else:
            vistos[nome] = 0
        saida.append(nome)
    return saida


def tentar_datas(df: pd.DataFrame) -> pd.DataFrame:
    """Converte em data as colunas de texto cujo nome sugere data."""
    pistas = ("data", "date", "dt_", "periodo", "período", "nascimento")
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_numeric_dtype(s) or pd.api.types.is_datetime64_any_dtype(s):
            continue
        if not any(p in c.lower() for p in pistas):
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                convertida = pd.to_datetime(s, errors="coerce", dayfirst=True, format="mixed")
            except (ValueError, TypeError):
                continue
        if s.notna().sum() and convertida.notna().sum() / s.notna().sum() >= 0.8:
            df[c] = convertida
    return df


@st.cache_data(show_spinner=False)
def listar_abas(conteudo: bytes, nome: str) -> list[str]:
    if nome.lower().endswith(".csv"):
        return []
    with pd.ExcelFile(io.BytesIO(conteudo)) as planilha:
        return [str(a) for a in planilha.sheet_names]


@st.cache_data(show_spinner=False)
def ler_arquivo(conteudo: bytes, nome: str, aba: str | None = None) -> pd.DataFrame:
    if nome.lower().endswith(".csv"):
        texto = None
        for codificacao in ("utf-8-sig", "cp1252", "latin-1"):
            try:
                texto = conteudo.decode(codificacao)
                break
            except UnicodeDecodeError:
                continue
        amostra = texto[:20000]
        try:
            separador = csv.Sniffer().sniff(amostra, delimiters=",;\t|").delimiter
        except csv.Error:
            separador = ";" if amostra.count(";") > amostra.count(",") else ","
        df = pd.read_csv(io.StringIO(texto), sep=separador, decimal="," if separador == ";" else ".")
    else:
        df = pd.read_excel(io.BytesIO(conteudo), sheet_name=aba if aba else 0)

    df.columns = nomes_unicos(df.columns)
    df = df.dropna(how="all").dropna(axis=1, how="all").reset_index(drop=True)
    return tentar_datas(df)


def classificar_colunas(df: pd.DataFrame):
    """Separa as colunas em numéricas, categóricas (poucos valores) e datas."""
    n = len(df)
    numericas, categoricas, datas = [], [], []
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_bool_dtype(s):
            categoricas.append(c)
            continue
        if pd.api.types.is_datetime64_any_dtype(s):
            datas.append(c)
            continue
        distintos = s.nunique(dropna=True)
        if pd.api.types.is_numeric_dtype(s):
            if distintos <= 1:
                continue
            # Inteiros quase todos diferentes = provavelmente um código/ID
            if pd.api.types.is_integer_dtype(s) and n > 20 and distintos / n > 0.9:
                continue
            numericas.append(c)
        elif 2 <= distintos <= 50:
            categoricas.append(c)
    # Colunas com casas decimais (medidas) primeiro, códigos inteiros depois
    numericas.sort(key=lambda c: 0 if pd.api.types.is_float_dtype(df[c]) else 1)
    return numericas, categoricas, datas


def tipo_amigavel(serie: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(serie):
        return "Sim/Não"
    if pd.api.types.is_datetime64_any_dtype(serie):
        return "Data"
    if pd.api.types.is_numeric_dtype(serie):
        return "Número"
    return "Texto"


# ==========================================================
# 5. GRÁFICOS
# ==========================================================
def grafico_pico(serie: pd.Series):
    valores = serie.dropna().astype(float)
    media = valores.mean()  # média de todos os valores, antes de recortar os extremos
    # Valores muito extremos espremem o gráfico: exibe só a faixa principal (até o percentil 98)
    fora = 0
    p_baixo, p_alto = valores.quantile([0.02, 0.98])
    amplitude_central = p_alto - p_baixo
    if amplitude_central > 0 and (valores.max() - valores.min()) > 3 * amplitude_central:
        dentro = valores.between(p_baixo, p_alto)
        fora = int((~dentro).sum())
        valores = valores[dentro]
    inteiro = bool((valores % 1 == 0).all()) and valores.nunique() <= 30
    if inteiro:
        bordas = np.arange(valores.min() - 0.5, valores.max() + 1.5, 1.0)
    else:
        bordas = np.histogram_bin_edges(valores, bins=int(np.clip(np.sqrt(len(valores)), 8, 40)))
    contagens, bordas = np.histogram(valores, bins=bordas)
    centros = (bordas[:-1] + bordas[1:]) / 2
    largura = (bordas[1] - bordas[0]) * 0.86
    pico = int(contagens.argmax())
    cores = [AZUL if i == pico else AZUL_CLARO for i in range(len(contagens))]
    faixas = np.stack([bordas[:-1], bordas[1:]], axis=-1)

    fig = go.Figure(go.Bar(
        x=centros, y=contagens, width=largura, marker=dict(color=cores, line_width=0),
        customdata=faixas,
        hovertemplate="De %{customdata[0]:,.1f} a %{customdata[1]:,.1f}<br><b>%{y:,.0f}</b> registros<extra></extra>",
    ))
    fig.add_vline(x=media, line_dash="dot", line_color=VERDE, line_width=2)
    fig.add_annotation(x=media, y=1, yref="paper", text=f"média {fmt_auto(media)}", showarrow=False,
                       yshift=10, font=dict(color=VERDE, size=11, family=FONTE))
    fig.add_annotation(x=centros[pico], y=contagens[pico], text=f"<b>Pico · {fmt(contagens[pico])}</b>",
                       showarrow=False, yshift=16, bgcolor=AZUL, bordercolor=AZUL, borderpad=5,
                       font=dict(color="white", size=11, family=FONTE))
    estilizar(fig, altura=330)
    fig.update_layout(bargap=0.1, yaxis_range=[0, contagens.max() * 1.25])
    texto_pico = (f"{fmt_auto(bordas[pico] + 0.5)}" if inteiro
                  else f"{fmt_auto(bordas[pico])} a {fmt_auto(bordas[pico + 1])}")
    return fig, texto_pico, int(contagens[pico]), fora


def grafico_rosca(serie: pd.Series, total: int):
    agrupada = agrupar_outros(serie, 5)
    contagem = agrupada.value_counts()
    if "Outros" in contagem.index:  # "Outros" sempre por último
        contagem = pd.concat([contagem.drop("Outros"), contagem[["Outros"]]])
    cores = [CINZA_OUTROS if r == "Outros" else PALETA[i % len(PALETA)] for i, r in enumerate(contagem.index)]
    fig = go.Figure(go.Pie(
        labels=[curto(r, 24) for r in contagem.index], values=contagem.values, hole=0.68, sort=False,
        marker=dict(colors=cores, line=dict(color="white", width=3)), textinfo="none",
        customdata=list(contagem.index),
        hovertemplate="<b>%{customdata}</b><br>%{value:,.0f} registros · %{percent}<extra></extra>",
    ))
    fig.add_annotation(text=f"<b style='font-size:26px;color:{TINTA}'>{fmt(total)}</b><br>registros",
                       showarrow=False, font=dict(size=12, color=TINTA_SUAVE, family=FONTE))
    estilizar(fig, altura=330, legenda=True)
    fig.update_layout(legend=dict(orientation="h", y=-0.05, yanchor="top", x=0.5, xanchor="center"),
                      margin=dict(l=4, r=4, t=10, b=4))
    return fig, contagem


def grafico_ranking(rotulos, valores, cor_destaque, cor_base, formato=",.0f", sufixo=" registros"):
    rotulos, valores = list(rotulos)[::-1], list(valores)[::-1]  # maior no topo
    cores = [cor_base] * len(valores)
    if cores:
        cores[-1] = cor_destaque
    fig = go.Figure(go.Bar(
        x=valores, y=[curto(r) for r in rotulos], orientation="h", customdata=rotulos,
        marker=dict(color=cores, line_width=0),
        text=[fmt_auto(v) for v in valores], textposition="outside", cliponaxis=False,
        textfont=dict(color=TINTA, size=12, family=FONTE),
        hovertemplate=f"<b>%{{customdata}}</b><br>%{{x:{formato}}}{sufixo}<extra></extra>",
    ))
    estilizar(fig, altura=max(260, 36 * len(valores) + 40))
    fig.update_xaxes(showgrid=True, gridcolor=GRADE, showticklabels=False)
    fig.update_yaxes(showgrid=False, tickfont=dict(color=TINTA, size=12))
    fig.update_layout(margin=dict(l=4, r=48, t=8, b=4))
    return fig


def grafico_composicao(df: pd.DataFrame, col_linhas: str, col_cores: str):
    linhas = como_texto(df[col_linhas])
    principais = linhas.value_counts().head(10).index
    filtro = linhas.isin(principais)
    tabela = pd.crosstab(linhas[filtro], agrupar_outros(df.loc[filtro, col_cores], 5))
    tabela = tabela.loc[tabela.sum(axis=1).sort_values().index]
    if "Outros" in tabela.columns:
        tabela = tabela[[c for c in tabela.columns if c != "Outros"] + ["Outros"]]
    percentual = tabela.div(tabela.sum(axis=1), axis=0) * 100

    fig = go.Figure()
    for i, categoria in enumerate(tabela.columns):
        fig.add_bar(
            y=[curto(r) for r in tabela.index], x=percentual[categoria], name=curto(categoria, 22), orientation="h",
            marker=dict(color=CINZA_OUTROS if categoria == "Outros" else PALETA[i % len(PALETA)], line_width=0),
            customdata=np.stack([tabela[categoria].values, list(tabela.index)], axis=-1),
            hovertemplate=f"<b>%{{customdata[1]}}</b><br>{esc(categoria)}: %{{x:.1f}}% "
                          "(%{customdata[0]:,.0f})<extra></extra>",
        )
    estilizar(fig, altura=max(300, 38 * len(tabela) + 70), legenda=True)
    fig.update_layout(barmode="stack", barcornerradius=4, bargap=0.32)
    fig.update_xaxes(showgrid=True, gridcolor=GRADE, ticksuffix="%", range=[0, 100])
    fig.update_yaxes(showgrid=False, tickfont=dict(color=TINTA, size=12))
    return fig


def grafico_tempo(serie_datas: pd.Series):
    datas = serie_datas.dropna()
    diario = (datas.max() - datas.min()).days <= 90
    contagem = datas.dt.to_period("D" if diario else "M").value_counts().sort_index()
    eixo_x = contagem.index.to_timestamp()
    fig = go.Figure(go.Scatter(
        x=eixo_x, y=contagem.values, mode="lines", line=dict(color=AZUL, width=3, shape="spline"),
        fill="tozeroy", fillcolor="rgba(30,136,229,0.12)",
        hovertemplate="%{x|%d/%m/%Y}<br><b>%{y:,.0f}</b> registros<extra></extra>",
    ))
    if len(contagem):
        i = int(np.argmax(contagem.values))
        fig.add_trace(go.Scatter(x=[eixo_x[i]], y=[contagem.values[i]], mode="markers",
                                 marker=dict(size=11, color=AMARELO, line=dict(color="white", width=3)),
                                 hoverinfo="skip"))
    estilizar(fig, altura=300)
    return fig, ("dia" if diario else "mês")


# ==========================================================
# 6. TELA DE BOAS-VINDAS
# ==========================================================
def titulo_animado() -> str:
    palavras = [("Sua", False), ("planilha", False), ("vira", False), ("um", False),
                ("painel", True), ("bonito", True), ("em", False), ("segundos", False)]
    return " ".join(
        f'<span class="{"palavra grad" if destaque else "palavra"}" style="--i:{i}">{p}</span>'
        for i, (p, destaque) in enumerate(palavras)
    )


def numero_animado(valor, casas: int = 0, sufixo: str = "") -> str:
    """Atributos para o JS animar a contagem do número até o valor final."""
    if valor is None or pd.isna(valor):
        return ""
    return f' data-alvo="{float(valor)}" data-casas="{casas}" data-sufixo="{esc(sufixo)}"'


def casas_auto(valor) -> int:
    if valor is None or pd.isna(valor):
        return 0
    v = float(valor)
    if abs(v) >= 1000 or v.is_integer():
        return 0
    return 2 if abs(v) < 100 else 1


def tela_boas_vindas() -> None:
    html_bloco(CSS_SEM_LATERAL)
    html_bloco(f"""
    <div class="hero">
      <span class="hero-badge"><i></i>Dashboard Automático</span>
      <h1>{titulo_animado()}</h1>
      <p>Arraste um arquivo <b>.xlsx</b>, <b>.xls</b> ou <b>.csv</b> abaixo. Os gráficos, indicadores
      e filtros são montados automaticamente — sem fórmulas, sem configuração.</p>
    </div>
    """)

    _, meio, _ = st.columns([1, 2.2, 1])
    with meio:
        arquivo = st.file_uploader(
            "Envie sua planilha", type=["csv", "xls", "xlsx"],
            label_visibility="collapsed", key="uploader",
        )

    html_bloco(f"""
    <div class="passos">
      <div class="passo cor-azul">
        <div class="num">1</div><h4>Arraste o arquivo</h4>
        <p>Solte a planilha na área acima ou clique em <b>Browse files</b> para procurar no computador.</p>
        <div class="mini"><div class="mini-arquivo">.xlsx · .xls · .csv</div></div>
      </div>
      <div class="passo cor-verde">
        <div class="num">2</div><h4>Filtre do seu jeito</h4>
        <p>Use a barra lateral para escolher categorias e faixas de valores. Tudo atualiza na hora.</p>
        <div class="mini"><span class="mini-chip">Categoria</span><span class="mini-chip">Cidade</span><span class="mini-chip">Status</span></div>
      </div>
      <div class="passo cor-amarelo">
        <div class="num">3</div><h4>Explore os gráficos</h4>
        <p>Passe o mouse sobre os gráficos para ver detalhes e baixe os dados filtrados quando quiser.</p>
        <div class="mini">
          <span class="mini-barra" style="--c:{AZUL_CLARO};height:40%"></span>
          <span class="mini-barra" style="--c:{AZUL};height:75%;animation-delay:.3s"></span>
          <span class="mini-barra" style="--c:{VERDE};height:55%;animation-delay:.6s"></span>
          <span class="mini-barra" style="--c:{AMARELO};height:95%;animation-delay:.9s"></span>
          <span class="mini-barra" style="--c:{VERDE_CLARO};height:35%;animation-delay:1.2s"></span>
        </div>
      </div>
    </div>
    <div class="privacidade">{icone("cadeado")}Seus dados ficam no seu computador — nada é enviado para a internet.</div>
    """)

    if arquivo is not None:
        st.session_state.clear()
        st.session_state["arquivo"] = {"nome": arquivo.name, "conteudo": arquivo.getvalue()}
        st.rerun()


def voltar_ao_inicio() -> None:
    st.session_state.clear()
    st.rerun()


# ==========================================================
# 7. APLICATIVO
# ==========================================================
html_bloco(CSS)
st.html(FX_JS, unsafe_allow_javascript=True)

if "arquivo" not in st.session_state:
    tela_boas_vindas()
    st.stop()

arquivo = st.session_state["arquivo"]
nome_arquivo, conteudo = arquivo["nome"], arquivo["conteudo"]

# ---------- Barra lateral: arquivo ----------
with st.sidebar:
    html_bloco(f"""
    <div class="marca"><div class="marca-logo">{icone("grafico")}</div>
    <div><div class="marca-nome">Dashboard</div><div class="marca-sub">Automático</div></div></div>
    <div class="arquivo-chip"><div class="ico">{icone("arquivo")}</div>
    <div style="min-width:0"><div class="nome" title="{esc(nome_arquivo)}">{esc(nome_arquivo)}</div>
    <div class="meta">{fmt(len(conteudo) / 1024, 0)} KB · carregado</div></div></div>
    """)
    if st.button("↺  Carregar outro arquivo", width="stretch"):
        voltar_ao_inicio()

try:
    abas = listar_abas(conteudo, nome_arquivo)
    with st.sidebar:
        aba = st.selectbox("Aba da planilha", abas, key="aba") if len(abas) > 1 else (abas[0] if abas else None)
    with st.spinner("Lendo sua planilha..."):
        df = ler_arquivo(conteudo, nome_arquivo, aba)
except Exception as erro:  # noqa: BLE001 — mensagem amigável para qualquer falha de leitura
    st.error("Não consegui ler este arquivo. Confira se ele não está aberto em outro programa "
             "ou corrompido, e tente novamente.")
    with st.expander("Detalhes técnicos"):
        st.code(str(erro))
    if st.button("Escolher outro arquivo"):
        voltar_ao_inicio()
    st.stop()

if df.empty:
    st.warning("A planilha está vazia. Escolha outro arquivo ou outra aba.")
    st.stop()

numericas, categoricas, datas = classificar_colunas(df)
prefixo = f"{aba or 'csv'}__"  # chaves dos widgets mudam ao trocar de aba


def indice(lista, valor):
    return lista.index(valor) if valor in lista else 0


# Escolhas automáticas (podem ser alteradas pelo usuário)
distintos = {c: df[c].nunique() for c in categoricas}
cat_principal = next((c for c in categoricas if 6 <= distintos[c] <= 50),
                     max(categoricas, key=distintos.get) if categoricas else None)
opcoes_rosca = [c for c in categoricas if c != cat_principal]
cat_rosca = next((c for c in opcoes_rosca if 3 <= distintos[c] <= 8), opcoes_rosca[0] if opcoes_rosca else None)
num_principal = numericas[0] if numericas else None

with st.sidebar:
    with st.expander("🎨  Personalizar gráficos"):
        if categoricas:
            cat_principal = st.selectbox("Categoria principal (ranking)", categoricas,
                                         index=indice(categoricas, cat_principal), key=prefixo + "g_cat")
            opcoes_rosca = [c for c in categoricas if c != cat_principal]
            if opcoes_rosca:
                cat_rosca = st.selectbox("Categoria da rosca", opcoes_rosca,
                                         index=indice(opcoes_rosca, cat_rosca), key=prefixo + "g_rosca")
            else:
                cat_rosca = None
        if numericas:
            num_principal = st.selectbox("Coluna numérica", numericas,
                                         index=indice(numericas, num_principal), key=prefixo + "g_num")

    # ---------- Filtros ----------
    html_bloco('<div class="lateral-titulo">Filtros</div>')
    selecoes = {}
    for posicao, coluna in enumerate(categoricas):
        alvo = st.container() if posicao < 5 else None
        if posicao == 5:
            mais_filtros = st.expander(f"Mais filtros ({len(categoricas) - 5})")
        container = alvo if alvo is not None else mais_filtros
        opcoes = sorted(como_texto(df[coluna]).unique())
        selecoes[coluna] = container.multiselect(curto(coluna, 40), opcoes, placeholder="Todos",
                                                 key=prefixo + "f_" + coluna)

    faixa = None
    if num_principal:
        serie_num = df[num_principal].dropna()
        minimo, maximo = serie_num.min(), serie_num.max()
        if minimo < maximo:
            if pd.api.types.is_integer_dtype(serie_num):
                minimo, maximo = int(minimo), int(maximo)
            else:
                minimo, maximo = float(minimo), float(maximo)
            faixa = st.slider(f"Faixa de {curto(num_principal, 30)}", minimo, maximo, (minimo, maximo),
                              key=prefixo + "f_faixa_" + num_principal)

    if st.button("Limpar filtros", width="stretch"):
        for chave in [k for k in st.session_state if str(k).startswith(prefixo + "f_")]:
            del st.session_state[chave]
        st.rerun()

# ---------- Aplica filtros ----------
filtrado = df
filtros_ativos = 0
for coluna, escolhidos in selecoes.items():
    if escolhidos:
        filtrado = filtrado[como_texto(filtrado[coluna]).isin(escolhidos)]
        filtros_ativos += 1
if faixa and (faixa[0] > df[num_principal].min() or faixa[1] < df[num_principal].max()):
    filtrado = filtrado[filtrado[num_principal].between(faixa[0], faixa[1])]
    filtros_ativos += 1

total, n_filtrado = len(df), len(filtrado)

# ---------- Cabeçalho ----------
titulo = nome_arquivo.rsplit(".", 1)[0].replace("_", " ")
agora = datetime.now().strftime("%d/%m/%Y às %H:%M")
chip_filtro = (f'<span class="chip"><i style="background:{AMARELO}"></i>{filtros_ativos} filtro(s) ativo(s)</span>'
               if filtros_ativos else f'<span class="chip"><i style="background:{CINZA_OUTROS}"></i>Sem filtros</span>')
html_bloco(f"""
<div class="topo">
  <div><div class="eyebrow"><i></i>Painel gerado automaticamente</div>
  <h1 class="titulo">{esc(curto(titulo, 70))}</h1>
  <p class="subtitulo">{fmt(total)} registros · {df.shape[1]} colunas{f" · aba {esc(aba)}" if aba else ""} · atualizado em {agora}</p></div>
  <div class="chips">
    <span class="chip"><i style="background:{AZUL}"></i>{len(numericas)} numéricas</span>
    <span class="chip"><i style="background:{VERDE}"></i>{len(categoricas)} categorias</span>
    {chip_filtro}
  </div>
</div>
""")

if n_filtrado == 0:
    st.info("Nenhum registro corresponde aos filtros escolhidos. Ajuste ou limpe os filtros na barra lateral.")
    st.stop()

# ---------- Cartões de métricas ----------
pct_registros = n_filtrado / total * 100
celulas_vazias = int(filtrado.isna().sum().sum())
completude = (1 - celulas_vazias / filtrado.size) * 100 if filtrado.size else 0


def kpi(cor, nome_icone, rotulo, valor, rodape, barra=None, texto=False, animar=""):
    trilho = f'<div class="kpi-trilho"><span style="width:{barra:.1f}%"></span></div>' if barra is not None else ""
    classe_valor = "kpi-valor texto" if texto else "kpi-valor"
    return (f'<div class="kpi cor-{cor}"><div class="kpi-topo"><div class="kpi-icone">{icone(nome_icone)}</div>'
            f'<div class="kpi-rotulo" title="{esc(rotulo)}">{esc(rotulo)}</div></div>'
            f'<div class="{classe_valor}" title="{esc(valor)}"{animar}>{esc(valor)}</div>'
            f'<div class="kpi-rodape">{rodape}</div>{trilho}</div>')


cartoes = [
    kpi("azul", "linhas", "Registros", fmt(n_filtrado),
        f"<b>{fmt(pct_registros, 0)}%</b> do total de {fmt(total)}", pct_registros,
        animar=numero_animado(n_filtrado)),
    kpi("verde", "check", "Dados preenchidos", f"{fmt(completude, 1)}%",
        f"<b>{fmt(celulas_vazias)}</b> células vazias", completude,
        animar=numero_animado(round(completude, 1), 1, "%")),
]
if num_principal:
    serie = filtrado[num_principal].dropna()
    cartoes.append(kpi("amarelo", "tendencia", f"Média · {num_principal}", fmt_auto(serie.mean()),
                       f"mediana <b>{fmt_auto(serie.median())}</b> · máx. <b>{fmt_auto(serie.max())}</b>",
                       animar=numero_animado(serie.mean(), casas_auto(serie.mean()))))
else:
    cartoes.append(kpi("amarelo", "tendencia", "Colunas", fmt(df.shape[1]),
                       f"<b>{len(categoricas)}</b> categorias · <b>{len(datas)}</b> datas"))
if cat_principal:
    frequencias = como_texto(filtrado[cat_principal]).value_counts()
    lider, qtd_lider = frequencias.index[0], int(frequencias.iloc[0])
    pct_lider = qtd_lider / n_filtrado * 100
    cartoes.append(kpi("azul", "estrela", f"Mais frequente · {cat_principal}", lider,
                       f"<b>{fmt(qtd_lider)}</b> registros ({fmt(pct_lider, 0)}%)", pct_lider, texto=True))
else:
    cartoes.append(kpi("azul", "estrela", "Colunas", fmt(df.shape[1]), "na planilha"))

html_bloco(f'<div class="bento">{"".join(cartoes)}</div>')

# ---------- Linha 1: Pico + Rosca ----------
col_a, col_b = st.columns([1.65, 1], gap="medium")
with col_a:
    with st.container(key="card_pico"):
        if num_principal and filtrado[num_principal].notna().sum() > 1:
            fig, faixa_pico, qtd_pico, fora = grafico_pico(filtrado[num_principal])
            serie = filtrado[num_principal].dropna()
            aviso = f" · {fmt(fora)} valores extremos fora do gráfico" if fora else ""
            cabecalho_card(
                f"Distribuição de {num_principal}",
                f"A maior concentração está em <b>{esc(faixa_pico)}</b> com <b>{fmt(qtd_pico)}</b> registros{aviso}",
                tag="Pico", cor=AZUL,
            )
            st.plotly_chart(fig, width="stretch", config=CONFIG_GRAFICO, key="g_pico")
            html_bloco(
                '<div class="estatisticas">'
                + "".join(f'<div class="estatistica"><span>{r}</span><b{numero_animado(v, casas_auto(v))}>{fmt_auto(v)}</b></div>' for r, v in [
                    ("Média", serie.mean()), ("Mediana", serie.median()),
                    ("Mínimo", serie.min()), ("Máximo", serie.max())])
                + "</div>"
            )
        else:
            cabecalho_card("Distribuição numérica")
            card_vazio("Não encontrei colunas numéricas suficientes nesta planilha.")

with col_b:
    with st.container(key="card_rosca"):
        alvo_rosca = cat_rosca or cat_principal
        if alvo_rosca:
            fig, contagem = grafico_rosca(filtrado[alvo_rosca], n_filtrado)
            lider = contagem.index[0]
            cabecalho_card(
                f"Proporção por {alvo_rosca}",
                f"<b>{esc(curto(lider, 30))}</b> representa {fmt(contagem.iloc[0] / n_filtrado * 100, 0)}% do total",
                tag=f"{contagem.size} grupos", cor=VERDE,
            )
            st.plotly_chart(fig, width="stretch", config=CONFIG_GRAFICO, key="g_rosca")
        else:
            cabecalho_card("Proporção por categoria")
            card_vazio("Não encontrei colunas de categoria nesta planilha.")

# ---------- Linha 2: Ranking + Média por categoria ----------
if cat_principal:
    col_c, col_d = st.columns(2, gap="medium")
    contagem = como_texto(filtrado[cat_principal]).value_counts().head(10)
    with col_c:
        with st.container(key="card_ranking"):
            cabecalho_card(f"Top {len(contagem)} · {cat_principal}", "Quantidade de registros por grupo",
                           tag="Ranking", cor=AZUL)
            st.plotly_chart(grafico_ranking(contagem.index, contagem.values, AZUL, AZUL_CLARO),
                            width="stretch", config=CONFIG_GRAFICO, key="g_ranking")
    with col_d:
        with st.container(key="card_media"):
            if num_principal:
                grupos = como_texto(filtrado[cat_principal])
                medias = (filtrado[num_principal].groupby(grupos).mean()
                          .reindex(contagem.index).dropna().sort_values(ascending=False))
                cabecalho_card(f"Média de {num_principal}", f"Por {esc(cat_principal)} (mesmos grupos do ranking)",
                               tag="Comparativo", cor=VERDE)
                st.plotly_chart(grafico_ranking(medias.index, medias.values, VERDE, VERDE_CLARO,
                                                formato=",.2f", sufixo=""),
                                width="stretch", config=CONFIG_GRAFICO, key="g_media")
            else:
                cabecalho_card("Comparativo numérico")
                card_vazio("Sem colunas numéricas para comparar entre grupos.")

# ---------- Linha 3: Composição ----------
if cat_principal and cat_rosca:
    with st.container(key="card_composicao"):
        cabecalho_card(f"Composição de {cat_principal} por {cat_rosca}",
                       "Cada barra soma 100% — compare a mistura entre os grupos", tag="100% empilhado", cor=AMARELO)
        st.plotly_chart(grafico_composicao(filtrado, cat_principal, cat_rosca),
                        width="stretch", config=CONFIG_GRAFICO, key="g_composicao")

# ---------- Linha 4: Evolução no tempo ----------
if datas:
    with st.container(key="card_tempo"):
        col_data = datas[0]
        if len(datas) > 1:
            col_data = st.selectbox("Coluna de data", datas, key=prefixo + "g_data")
        if filtrado[col_data].notna().sum() > 1:
            fig, granularidade = grafico_tempo(filtrado[col_data])
            cabecalho_card(f"Evolução ao longo do tempo · {col_data}", f"Registros por {granularidade}",
                           tag="Tendência", cor=AZUL)
            st.plotly_chart(fig, width="stretch", config=CONFIG_GRAFICO, key="g_tempo")
        else:
            cabecalho_card("Evolução ao longo do tempo")
            card_vazio("Datas insuficientes para montar a linha do tempo.")

# ---------- Tabelas ----------
st.write("")
aba_dados, aba_resumo = st.tabs(["📋  Dados", "🔎  Resumo das colunas"])
with aba_dados:
    st.dataframe(filtrado, width="stretch", height=440, hide_index=True)
    st.download_button(
        "⬇  Baixar dados filtrados (CSV para Excel)",
        data=filtrado.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
        file_name=f"{titulo} - filtrado.csv", mime="text/csv",
    )
with aba_resumo:
    resumo = pd.DataFrame({
        "Coluna": filtrado.columns,
        "Tipo": [tipo_amigavel(filtrado[c]) for c in filtrado.columns],
        "Preenchido": [filtrado[c].notna().mean() * 100 for c in filtrado.columns],
        "Valores distintos": [filtrado[c].nunique() for c in filtrado.columns],
        "Exemplo": [str(filtrado[c].dropna().iloc[0]) if filtrado[c].notna().any() else "–"
                    for c in filtrado.columns],
    })
    st.dataframe(
        resumo, width="stretch", hide_index=True, height=440,
        column_config={"Preenchido": st.column_config.ProgressColumn(
            "Preenchido", format="%.0f%%", min_value=0, max_value=100)},
    )
