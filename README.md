<p align="center"><img src="assets/Logo-Dashboard_Auto.svg" alt="Dashboard Auto" width="420"></p>

Transforme qualquer planilha em um painel interativo, sem programar.
Arraste um arquivo **.xlsx**, **.xls** ou **.csv** e o painel monta sozinho os indicadores, os gráficos, os filtros e a tabela.

Tudo roda **no seu computador**: a planilha não é enviada para a internet.

![Painel no modo claro](docs/painel-claro.jpg)

<table>
  <tr>
    <td><img src="docs/tela-inicial-noturno.jpg" alt="Tela inicial no modo noturno"></td>
    <td><img src="docs/painel-noturno.jpg" alt="Painel no modo noturno"></td>
  </tr>
  <tr>
    <td align="center"><sub>Tela inicial — modo noturno</sub></td>
    <td align="center"><sub>Painel — modo noturno</sub></td>
  </tr>
</table>

<sub>As imagens usam uma planilha de vendas fictícia.</sub>

---

## 🚀 Como usar (passo a passo)

Há duas formas de usar. Para quem não mexe com computador, use a **versão aplicativo**.

### Opção A — Versão aplicativo (recomendada)

Não precisa instalar nada, nem ser administrador, nem ter internet. Funciona em **Windows 10 e 11** (64 bits).

1. Receba o arquivo **`Dashboard Auto.zip`** **no computador** (veja [Como enviar](#-como-enviar-para-alguém)) e baixe-o.
2. Clique com o botão direito no ZIP → *Extrair tudo...*. Sugestão: extraia em **Documentos**, não em Downloads, para a pasta não ser apagada numa limpeza.
3. Na pasta extraída, dê dois cliques em **`Abrir Dashboard`**.
   - Se aparecer *"Deseja executar este arquivo?"*, clique em **Executar**.
   - Se aparecer *"O Windows protegeu o computador"*, clique em **Mais informações → Executar assim mesmo**. Esse aviso aparece com qualquer arquivo baixado da internet; só acontece na primeira vez.
4. O painel abre numa **janela própria**, com cara de aplicativo.
   Na primeira vez, um atalho **Dashboard Auto** com o ícone é criado na Área de Trabalho.
5. Para fechar, feche a janela. O painel se desliga sozinho depois de 1 minuto.

### Opção B — Com o Python instalado

#### 1. Instale o Python (só na primeira vez)

1. Baixe o Python em **<https://www.python.org/downloads/>** (botão amarelo).
2. Durante a instalação, **marque a caixa "Add python.exe to PATH"**. Esse passo é importante.
3. Termine a instalação normalmente.

#### 2. Abra o painel

1. Extraia **toda** a pasta do ZIP (clique com o botão direito → *Extrair tudo*). Não rode de dentro do ZIP.
2. Dê dois cliques em **`Iniciar_Dashboard.bat`**.
3. Na primeira vez, ele instala sozinho o que precisa. Isso pode levar alguns minutos.
4. O navegador abre com o painel. É só **arrastar a planilha** para a área indicada.

#### 3. Para fechar

O painel fica rodando numa janela **minimizada** na barra de tarefas, chamada *"Dashboard Automatico"*.
Feche essa janela para encerrar.

---

## ✨ O que o painel faz

| Recurso | Descrição |
|---|---|
| **Detecção automática** | Identifica sozinho as colunas de números, categorias e datas. Colunas de código ou ID (como matrícula e RA) são ignoradas nos gráficos. |
| **Indicadores** | Total de registros, % de dados preenchidos, média da coluna numérica principal e o valor mais frequente. |
| **Distribuição (pico)** | Histograma que destaca a faixa mais comum e mostra a média. Valores muito extremos ficam fora do gráfico, mas continuam nos cálculos. |
| **Proporção** | Gráfico de rosca com as principais categorias. |
| **Ranking e comparativo** | Top 10 grupos e a média numérica de cada um. |
| **Composição** | Barras 100% empilhadas cruzando duas categorias. |
| **Linha do tempo** | Aparece automaticamente quando a planilha tem colunas de data. |
| **Filtros** | Na barra lateral, por categoria e por faixa de valores. Tudo atualiza na hora. |
| **Exportar** | Baixa os dados filtrados em CSV pronto para abrir no Excel. |
| **Várias abas** | Em arquivos Excel com mais de uma aba, dá para escolher qual analisar. |
| **Modo noturno** | Botão ☀️/🌙 no canto superior direito. Alterna entre o tema claro e o azul petróleo, e a planilha continua carregada. |
| **Animações** | Cartões que reagem ao mouse (luz, borda brilhante e inclinação 3D), números que contam até o valor e gráficos que crescem ao aparecer. |

Arquivos CSV podem usar `,` ou `;` como separador, e vírgula como casa decimal. Acentos funcionam em qualquer codificação.

---

## 🔒 Privacidade

- A planilha é lida **apenas no seu computador**, pelo servidor local do Streamlit.
- O painel só aceita acesso do próprio computador (`server.address = "localhost"`). Outras pessoas na mesma rede Wi-Fi não conseguem abri-lo.
- A coleta de estatísticas de uso do Streamlit está desligada (`gatherUsageStats = false`).
- Nenhum dado da planilha é enviado para a internet. A única coisa baixada da internet é a fonte das letras (Google Fonts); sem conexão, o painel usa a fonte do sistema.
- O `.gitignore` do projeto impede que planilhas (`.xlsx`, `.xls`, `.csv`) sejam enviadas ao GitHub por engano.

---

## 🗂️ Estrutura do projeto

```
Dashboard Auto/
├── app.py                   # O painel (leitura da planilha, gráficos, filtros)
├── Iniciar_Dashboard.bat    # Iniciador de dois cliques (opção B, com Python instalado)
├── iniciar.py               # Iniciador da versão aplicativo (janela própria, atalho, desligamento)
├── empacotar.py             # Gera a versão aplicativo em dist/
├── requirements.txt         # Bibliotecas Python necessárias
├── assets/
│   ├── style.css            # Todo o visual (cores, cartões, animações em CSS)
│   ├── fx.js                # Animações que seguem o mouse + botão de tema
│   ├── Logo-Dashboard_Auto.svg  # Logo com o nome (tela inicial e barra lateral)
│   ├── App-Dashboard_Auto.svg   # Símbolo das barras (origem dos ícones)
│   ├── icone.png            # Ícone da aba do navegador
│   └── icone.ico            # Ícone do atalho do aplicativo
├── .streamlit/
│   └── config.toml          # Temas claro e noturno do Streamlit
└── docs/                    # Imagens deste README
```

---

## 🛠️ Para quem vai mexer no código

### Rodar em modo de desenvolvimento

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

Também dá para usar o botão ▶ do VS Code (`python app.py`): o app percebe isso e se reinicia com o `streamlit run`.

### Onde mudar as cores

As cores estão em três lugares, um para cada parte do painel:

| Arquivo | O que controla |
|---|---|
| `assets/style.css` → blocos `:root` (claro) e `body:has(#tema-escuro)` (noturno) | Cartões, textos, bordas, fundo, botões |
| `.streamlit/config.toml` → `[theme.light]` e `[theme.dark]` | Componentes nativos: caixas de seleção, tabela, controle deslizante |
| `app.py` → seção *1. Configuração geral* | Cores dos gráficos (Plotly) |

Paleta principal: **Azul** `#1E88E5` · **Azul escuro** `#0D47A1` · **Verde** `#43A047` · **Amarelo** `#FDD835`.
No modo noturno, o fundo usa azul petróleo `#081A29` e os cartões `#0E2638`.

### Logo e ícones

- **`Logo-Dashboard_Auto.svg`** aparece na tela inicial e na barra lateral. No modo noturno, o `app.py` troca a cor das letras (`#081a29`) por um tom claro, para elas não sumirem no fundo escuro. Se mudar a cor das letras no logo, atualize essa troca em `logo_html()`.
- **`icone.png`** (aba do navegador) e **`icone.ico`** (atalho do aplicativo) foram gerados a partir do `App-Dashboard_Auto.svg`. Se o símbolo mudar, exporte de novo um PNG quadrado de 256 px e um `.ico` com os tamanhos 16 a 256 px.

### Animações

- **`assets/fx.js`**: o spotlight e a borda que seguem o mouse, a inclinação 3D, a contagem dos números, a aurora da tela inicial e o botão de tema. É carregado com `st.html(..., unsafe_allow_javascript=True)` e usa um único ouvinte de eventos no documento, então continua funcionando quando o Streamlit redesenha a página.
- **`assets/style.css`**, seção *Animações interativas*: as animações de entrada, as barras crescendo e a rosca girando.
- Quem ativa "reduzir animações" no Windows vê o painel sem movimento.

> ⚠️ O Streamlit descarta scripts que tenham marcação HTML dentro de textos JS (ex.: `'<svg>'`).
> Em `fx.js`, escreva `\x3c` no lugar de `<` dentro de strings.

### Como funciona o botão de tema

O Streamlit guarda o tema escolhido no navegador (`localStorage`, chave `stActiveTheme-/-v2`).
O botão troca esse valor e recarrega a página. Para a planilha não se perder na recarga, o `app.py` a mantém na memória do servidor local e a identifica por um código na barra de endereço (`?arquivo=...`). Ficam guardadas as 3 últimas planilhas, só enquanto o painel estiver aberto.

### Gerar a versão aplicativo

```bash
python empacotar.py
```

O script baixa o Python incorporável oficial (mesma versão do Python que rodou o script), instala as bibliotecas dentro dele, copia o painel e gera:

```
dist/
├── Dashboard Auto/          # pasta pronta (≈ 345 MB)
│   ├── Abrir Dashboard.bat
│   ├── LEIA-ME.txt
│   └── sistema/             # Python + bibliotecas + painel
└── Dashboard Auto.zip       # o mesmo, para enviar (≈ 120 MB)
```

Como o `iniciar.py` funciona:

- abre o painel numa janela de aplicativo do Edge (ou do Chrome; se nenhum existir, no navegador padrão);
- se o painel já estiver aberto, só abre a janela de novo;
- cria o atalho na Área de Trabalho na primeira vez e o refaz se a pasta mudar de lugar;
- desliga o servidor quando nenhuma janela fica aberta por 1 minuto;
- grava as mensagens em `%TEMP%\dashboard_auto.log`.

> A pasta `dist/` não vai para o GitHub.

---

## 📤 Como enviar para alguém

Envie **só o `dist/Dashboard Auto.zip`** (≈ 120 MB). Quem recebe precisa abrir num **computador com Windows**: no celular ou no Mac não funciona.

| Meio | Como | Observação |
|---|---|---|
| **WhatsApp** | Clipe 📎 → **Documento** → escolha o ZIP | Aceita arquivos de até 2 GB. A pessoa baixa pelo **WhatsApp Web** ou **WhatsApp Desktop** no computador. |
| **Google Drive / OneDrive** | Envie o arquivo e compartilhe o link | Bom se o WhatsApp Web for bloqueado no computador do trabalho. |
| **E-mail** | Evite | O ZIP passa do limite de anexo e e-mails de empresa costumam bloquear arquivos `.bat`. |

O ZIP **não contém nenhuma planilha**, só o programa. Os dados ficam no computador de quem usa.

---

## ❓ Problemas comuns

| Problema | Solução |
|---|---|
| "O Python não foi encontrado" | Reinstale o Python **marcando "Add python.exe to PATH"**. |
| "Não foi possível instalar as bibliotecas" | Verifique a internet. O registro do erro fica em `%TEMP%\dashboard_instalacao.log`. |
| "Não encontrei o app.py…" | Extraia o ZIP inteiro antes de abrir o `.bat`. |
| O navegador não abriu | Acesse <http://localhost:8501> manualmente. |
| "Não consegui ler este arquivo" | Feche a planilha no Excel e tente de novo, ou salve uma cópia como `.xlsx`. |
| Tudo aparece com cores diferentes | Abra pelo `.bat` ou pela pasta do projeto, para que o `.streamlit/config.toml` seja usado. |

---

Feito com [Streamlit](https://streamlit.io), [pandas](https://pandas.pydata.org) e [Plotly](https://plotly.com/python/).
