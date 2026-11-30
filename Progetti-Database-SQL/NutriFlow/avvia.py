from http.server import ThreadingHTTPServer
import threading
import webbrowser
from server import init_db, Handler

HOST = "127.0.0.1"
PORT = 5000
URL = f"http://{HOST}:{PORT}"

if __name__ == "__main__":
    init_db()
    print("\nNutriFlow è avviato.")
    print("Apri nel browser:", URL)
    print("Per chiudere il server premi CTRL+C nel Terminale.\n")
    threading.Timer(0.8, lambda: webbrowser.open(URL)).start()
    try:
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
    except OSError as e:
        if getattr(e, "errno", None) in (48, 98):
            print("La porta 5000 è già occupata. Probabilmente NutriFlow è già aperto.")
            webbrowser.open(URL)
        else:
            raise
