import subprocess
import time
import webbrowser
from pathlib import Path


def launch() -> None:
    project_root = Path(__file__).resolve().parent

    backend_process = subprocess.Popen(
        ["python", "-m", "uvicorn", "backend.api:app", "--reload"],
        cwd=project_root,
    )

    frontend_process = subprocess.Popen(
        ["python", "-m", "http.server", "5500"],
        cwd=project_root,
    )

    time.sleep(2)
    webbrowser.open("http://127.0.0.1:5500/frontend/index.html")
    webbrowser.open("http://127.0.0.1:8000/docs")

    print("Backend: http://127.0.0.1:8000")
    print("Frontend: http://127.0.0.1:5500/frontend/index.html")
    print("Press Ctrl+C to stop both servers.")

    try:
        backend_process.wait()
    except KeyboardInterrupt:
        pass
    finally:
        backend_process.terminate()
        frontend_process.terminate()


if __name__ == "__main__":
    launch()
