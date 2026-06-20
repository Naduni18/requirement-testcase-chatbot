import os
import socket
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path
from multiprocessing import freeze_support


PORT = 8501
URL = f"http://localhost:{PORT}"


def get_base_dir():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def get_log_path():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / "run_app_error.log"
    return Path(__file__).resolve().parent / "run_app_error.log"


def write_log(error_text):
    log_path = get_log_path()
    with open(log_path, "a", encoding="utf-8") as log_file:
        log_file.write("\n\n=== Application Error ===\n")
        log_file.write(error_text)


def is_port_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(1)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def open_browser_when_ready():
    for _ in range(90):
        if is_port_open(PORT):
            webbrowser.open_new(URL)
            return
        time.sleep(0.5)

    write_log("Streamlit did not start in time.")


def main():
    freeze_support()

    base_dir = get_base_dir()
    app_path = base_dir / "app.py"

    if not app_path.exists():
        raise FileNotFoundError(f"Could not find app.py at: {app_path}")

    os.environ["STREAMLIT_SERVER_HEADLESS"] = "true"
    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    os.environ["STREAMLIT_GLOBAL_DEVELOPMENT_MODE"] = "false"

    threading.Thread(target=open_browser_when_ready, daemon=True).start()

    from streamlit.web import cli as stcli

    sys.argv = [
        "streamlit",
        "run",
        str(app_path),
        "--server.port",
        str(PORT),
        "--server.headless",
        "true",
        "--browser.gatherUsageStats",
        "false",
        "--global.developmentMode",
        "false",
    ]

    stcli.main()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        error = traceback.format_exc()
        write_log(error)
        print(error)
        input("Application crashed. Press Enter to close...")