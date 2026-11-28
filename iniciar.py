"""
Iniciador do Dashboard Auto (versão aplicativo / portátil)
------------------------------------------------------------
Executado pelo pythonw.exe (sem janela de terminal). Ele:

1. Se o painel já estiver aberto, só abre a janela de novo.
2. Senão, liga o servidor local do Streamlit e abre o painel numa janela
   própria do Edge (ou do Chrome), com cara de aplicativo.
3. Cria, na primeira vez, um atalho com o ícone na Área de Trabalho.
4. Desliga o servidor sozinho quando a janela do painel fica fechada por 1 minuto.

Também funciona em modo de desenvolvimento:  python iniciar.py
"""
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

NOME_APP = "Dashboard Auto"
PASTA = Path(__file__).resolve().parent
PYTHONW = PASTA / "python" / "pythonw.exe"      # só existe na versão portátil
ICONE = PASTA / "assets" / "icone.ico"
PORTA_PADRAO = 8501
ESPERA_PARA_DESLIGAR = 60                        # segundos sem nenhuma janela aberta
SEM_JANELA = 0x08000000                          # CREATE_NO_WINDOW (Windows)

# O pythonw.exe não tem terminal: as mensagens vão para um registro na pasta temporária.
if sys.stdout is None or sys.stderr is None:
    registro = open(Path(tempfile.gettempdir()) / "dashboard_auto.log", "w", encoding="utf-8", buffering=1)
    sys.stdout = sys.stderr = registro


# ---------------------------------------------------------------- utilidades
def painel_respondendo(porta: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://localhost:{porta}/_stcore/health", timeout=1.5) as r:
            return r.status == 200
    except Exception:
        return False


def porta_livre(porta: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", porta))
            return True
        except OSError:
            return False


def abrir_janela(url: str) -> None:
    """Abre o painel numa janela de aplicativo (sem barra de endereço). Se não der, usa o navegador padrão."""
    bases = [os.environ.get(v, "") for v in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
    for rel in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
        for base in filter(None, bases):
            exe = Path(base) / rel
            if exe.exists():
                try:
                    subprocess.Popen([str(exe), f"--app={url}", "--window-size=1440,900"])
                    return
                except OSError:
                    pass
    webbrowser.open(url)


def criar_atalho() -> None:
    """Cria (uma vez) o atalho com o ícone na Área de Trabalho. Refaz se a pasta mudar de lugar."""
    if os.name != "nt" or not PYTHONW.exists():
        return
    marcador = PASTA / ".atalho_criado"
    try:
        if marcador.exists() and marcador.read_text(encoding="utf-8") == str(PASTA):
            return
    except OSError:
        pass

    def ps(texto) -> str:                       # aspas simples escapadas para o PowerShell
        return "'" + str(texto).replace("'", "''") + "'"

    comando = (
        "$d=[Environment]::GetFolderPath('Desktop');"
        f"$a=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d {ps(NOME_APP + '.lnk')}));"
        f"$a.TargetPath={ps(PYTHONW)};"
        f"$a.Arguments={ps(chr(34) + str(PASTA / 'iniciar.py') + chr(34))};"
        f"$a.WorkingDirectory={ps(PASTA)};"
        f"$a.IconLocation={ps(str(ICONE) + ',0')};"
        f"$a.Description={ps('Abrir o ' + NOME_APP)};"
        "$a.Save()"
    )
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", comando],
                           creationflags=SEM_JANELA, timeout=30, capture_output=True)
        if r.returncode == 0:
            marcador.write_text(str(PASTA), encoding="utf-8")
    except Exception as erro:                   # sem PowerShell / bloqueado pela TI: segue sem atalho
        print("Não foi possível criar o atalho:", erro)


def abrir_quando_pronto(porta: int) -> None:
    for _ in range(240):                        # até 2 minutos (primeira abertura pode demorar)
        if painel_respondendo(porta):
            abrir_janela(f"http://localhost:{porta}")
            return
        time.sleep(0.5)


def vigiar_janelas(Runtime) -> None:
    """Desliga o servidor quando nenhuma janela do painel fica aberta por ESPERA_PARA_DESLIGAR segundos."""
    while not Runtime.exists():
        time.sleep(0.5)
    gerenciador = getattr(Runtime.instance(), "_session_mgr", None)
    if gerenciador is None or not hasattr(gerenciador, "num_active_sessions"):
        return                                  # versão do Streamlit diferente: não desliga sozinho
    ja_abriu, fechado_desde = False, None
    while True:
        time.sleep(3)
        try:
            abertas = gerenciador.num_active_sessions()
        except Exception:
            return
        if abertas:
            ja_abriu, fechado_desde = True, None
        elif ja_abriu:
            fechado_desde = fechado_desde or time.monotonic()
            if time.monotonic() - fechado_desde > ESPERA_PARA_DESLIGAR:
                print("Nenhuma janela aberta: encerrando o painel.")
                os._exit(0)


# ---------------------------------------------------------------- início
def main() -> None:
    threading.Thread(target=criar_atalho, daemon=True).start()

    # Já está aberto? Só mostra a janela.
    if painel_respondendo(PORTA_PADRAO):
        abrir_janela(f"http://localhost:{PORTA_PADRAO}")
        time.sleep(2)                           # dá tempo de o atalho terminar
        return

    # Importa o Streamlit aqui, ANTES de criar as threads (importar ao mesmo tempo em duas threads trava o Python)
    from streamlit.runtime import Runtime
    from streamlit.web import cli as stcli

    porta = next((p for p in range(PORTA_PADRAO, PORTA_PADRAO + 20) if porta_livre(p)), PORTA_PADRAO)
    threading.Thread(target=abrir_quando_pronto, args=(porta,), daemon=True).start()
    threading.Thread(target=vigiar_janelas, args=(Runtime,), daemon=True).start()

    os.chdir(PASTA)                             # para usar o .streamlit/config.toml desta pasta
    sys.argv = ["streamlit", "run", str(PASTA / "app.py"),
                "--server.headless=true", f"--server.port={porta}"]
    sys.exit(stcli.main())


if __name__ == "__main__":
    main()
