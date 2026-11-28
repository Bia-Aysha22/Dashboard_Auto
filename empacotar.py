"""
Gera a versão aplicativo (portátil) do Dashboard Auto
------------------------------------------------------
Uso (no computador de quem desenvolve, com internet):

    python empacotar.py

Resultado em dist/:
    Dashboard Auto/          pasta pronta para usar
    Dashboard Auto.zip       o mesmo, compactado para enviar

A pasta leva um Python próprio (a "versão incorporável" oficial do python.org)
com todas as bibliotecas já instaladas. Quem recebe não precisa instalar nada,
não precisa ser administrador e não precisa de internet.

Requisito: rodar com o MESMO Python (versão e 64 bits) que vai dentro do pacote,
porque as bibliotecas são instaladas por ele. O script usa a versão em execução.
"""
import compileall
import platform
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

NOME = "Dashboard Auto"
RAIZ = Path(__file__).resolve().parent
DIST = RAIZ / "dist"
CACHE = RAIZ / "build"
DESTINO = DIST / NOME
SISTEMA = DESTINO / "sistema"
PYTHON = SISTEMA / "python"
SITE = PYTHON / "Lib" / "site-packages"

VERSAO = platform.python_version()
TAG = f"python{sys.version_info.major}{sys.version_info.minor}"
URL_PYTHON = f"https://www.python.org/ftp/python/{VERSAO}/python-{VERSAO}-embed-amd64.zip"

# Arquivos do app copiados para dentro de sistema/
ARQUIVOS_APP = ["app.py", "iniciar.py", "requirements.txt"]
PASTAS_APP = ["assets", ".streamlit"]

# Pastas de testes das bibliotecas (não são usadas pelo painel; só ocupam espaço)
TESTES = ["pandas/tests", "numpy/_core/tests", "numpy/tests", "numpy/linalg/tests", "numpy/fft/tests",
          "numpy/random/tests", "numpy/lib/tests", "numpy/ma/tests", "numpy/polynomial/tests",
          "numpy/typing/tests", "numpy/f2py/tests", "pyarrow/tests", "plotly/tests"]

ABRIR_BAT = r"""@echo off
rem Abre o Dashboard Auto (sem janela de terminal).
cd /d "%~dp0sistema"
if not exist "python\pythonw.exe" (
    echo.
    echo   Nao encontrei a pasta "sistema".
    echo   Extraia TODO o conteudo do ZIP antes de abrir este arquivo.
    echo.
    pause
    exit /b 1
)
start "" "python\pythonw.exe" "iniciar.py"
"""

LEIA_ME = f"""{NOME}
{'=' * len(NOME)}

COMO ABRIR
  1. Se veio em ZIP: clique com o botao direito no ZIP > "Extrair tudo...".
     (Nao abra de dentro do ZIP.)
  2. Na pasta extraida, de dois cliques em "Abrir Dashboard".
     - Se o Windows perguntar se deseja executar, clique em "Executar".
     - Se aparecer "O Windows protegeu o computador", clique em
       "Mais informacoes" e depois em "Executar assim mesmo".
       (Acontece so na primeira vez, com qualquer arquivo baixado.)
  3. O painel abre numa janela propria. Arraste a sua planilha para ele.

  Na primeira vez, um atalho "{NOME}" com o icone e criado na Area de Trabalho.
  Das proximas vezes, e so usar esse atalho.

COMO FECHAR
  Feche a janela do painel. Ele se desliga sozinho depois de 1 minuto.

PRIVACIDADE
  - Tudo roda neste computador. A planilha nao e enviada para a internet.
  - Ninguem mais na rede consegue abrir o painel.
  - A planilha fica so na memoria enquanto o painel esta aberto.

PROBLEMAS
  - A janela nao abriu: espere alguns segundos (a primeira vez e mais lenta)
    e de dois cliques de novo em "Abrir Dashboard".
  - Ainda nao abriu: acesse http://localhost:8501 no navegador.
  - Mudou a pasta de lugar? Abra pelo "Abrir Dashboard" uma vez: o atalho
    da Area de Trabalho e refeito.
  - Registro de erros: %TEMP%\\dashboard_auto.log
"""


def passo(texto: str) -> None:
    print(f"\n==> {texto}", flush=True)


def baixar_python() -> Path:
    CACHE.mkdir(exist_ok=True)
    arquivo = CACHE / f"python-{VERSAO}-embed-amd64.zip"
    if not arquivo.exists():
        passo(f"Baixando o Python {VERSAO} incorporável")
        urllib.request.urlretrieve(URL_PYTHON, arquivo)
    return arquivo


def main() -> None:
    if platform.system() != "Windows" or platform.architecture()[0] != "64bit":
        sys.exit("Rode este script num Windows 64 bits.")

    passo("Limpando dist/")
    if DIST.exists():
        shutil.rmtree(DIST)   # se falhar: feche janelas/terminais abertos dentro de dist/
    PYTHON.mkdir(parents=True)

    with zipfile.ZipFile(baixar_python()) as z:
        z.extractall(PYTHON)

    # Liga o "site" e a pasta de bibliotecas no Python incorporável
    pth = PYTHON / f"{TAG}._pth"
    pth.write_text(f"{TAG}.zip\n.\nLib\\site-packages\nimport site\n", encoding="utf-8")

    passo("Instalando as bibliotecas (pode levar alguns minutos)")
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                    "--no-warn-script-location", "--only-binary=:all:", "--target", str(SITE),
                    "-r", str(RAIZ / "requirements.txt")], check=True)

    passo("Removendo arquivos desnecessários")
    for rel in TESTES:
        shutil.rmtree(SITE / rel, ignore_errors=True)
    # Extensões do Jupyter e arquivos de compilação (só servem para programadores)
    for rel in ("bin", "share", "pyarrow/include", "pyarrow/src"):
        shutil.rmtree(SITE / rel, ignore_errors=True)
    for lib in (SITE / "pyarrow").glob("*.lib"):
        lib.unlink()
    for cache in SITE.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)

    passo("Copiando o painel")
    for nome in ARQUIVOS_APP:
        shutil.copy2(RAIZ / nome, SISTEMA / nome)
    for nome in PASTAS_APP:
        shutil.copytree(RAIZ / nome, SISTEMA / nome)
    (DESTINO / "Abrir Dashboard.bat").write_text(ABRIR_BAT.replace("\n", "\r\n"), encoding="ascii")
    (DESTINO / "LEIA-ME.txt").write_text(LEIA_ME.replace("\n", "\r\n"), encoding="utf-8-sig")

    passo("Pré-compilando (deixa a primeira abertura mais rápida)")
    subprocess.run([str(PYTHON / "python.exe"), "-m", "compileall", "-q", "-j", "0", str(SITE)],
                   check=False)

    passo("Testando se o Python do pacote carrega tudo")
    subprocess.run([str(PYTHON / "python.exe"), "-c",
                    "import streamlit, pandas, numpy, plotly, openpyxl, xlrd; print('ok')"], check=True)

    passo("Compactando o ZIP")
    zip_final = DIST / f"{NOME}.zip"
    with zipfile.ZipFile(zip_final, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for arq in sorted(DESTINO.rglob("*")):
            if arq.is_file():
                z.write(arq, arq.relative_to(DIST))

    tamanho_pasta = sum(a.stat().st_size for a in DESTINO.rglob("*") if a.is_file()) / 1e6
    print(f"\nPronto!\n  Pasta: {DESTINO}  ({tamanho_pasta:.0f} MB)"
          f"\n  ZIP:   {zip_final}  ({zip_final.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
