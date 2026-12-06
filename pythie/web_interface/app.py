"""
Interface Web — web_interface/app.py

Expose l'Oracle via :
  - REST  : POST /divine        (JSON : {"question": "..."})
  - WS    : événement ask_oracle (payload : {"question": "..."})
  - HTML  : GET /               (interface visiteur minimaliste)

Le design de l'interface est volontairement évocateur d'un terminal obsolète :
police monospace, fond noir, texte ambre — esthétique «machine antique».
"""
from flask import request
SESSIONS = {}

import logging
from flask import Flask, request, jsonify, render_template_string
from flask_socketio import SocketIO, emit

from pythie.core import Pythie

logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["SECRET_KEY"] = "delphes-mcmxcix"  # À remplacer en production
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

pythie = Pythie()

# ---------------------------------------------------------------------------
# Template HTML intégré — terminal oraculaire
# ---------------------------------------------------------------------------

TERMINAL_HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Ἡ Πυθία — L'Oracle</title>
  <style>
    :root {
      --amber: #ffb000;
      --dark:  #0a0a0a;
      --dim:   #555;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--dark);
      color: var(--amber);
      font-family: "Courier New", Courier, monospace;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 2rem;
    }
    header {
      text-align: center;
      margin-bottom: 3rem;
      letter-spacing: 0.2em;
    }
    header h1 { font-size: 2rem; }
    header p  { color: var(--dim); font-size: 0.8rem; margin-top: 0.5rem; }
    #console {
      width: 100%;
      max-width: 720px;
      border: 1px solid var(--amber);
      padding: 1.5rem;
      min-height: 200px;
      max-height: 400px;
      overflow-y: auto;
      margin-bottom: 1.5rem;
      white-space: pre-wrap;
      line-height: 1.7;
    }
    #console .user  { color: #ccc; }
    #console .oracle { color: var(--amber); }
    #console .ts    { color: var(--dim); font-size: 0.75rem; }
    form {
      display: flex;
      width: 100%;
      max-width: 720px;
      gap: 0.5rem;
    }
    input[type=text] {
      flex: 1;
      background: transparent;
      border: 1px solid var(--amber);
      color: var(--amber);
      font-family: inherit;
      font-size: 1rem;
      padding: 0.6rem 1rem;
      outline: none;
    }
    input[type=text]::placeholder { color: var(--dim); }
    button {
      background: var(--amber);
      color: var(--dark);
      border: none;
      font-family: inherit;
      font-size: 1rem;
      padding: 0.6rem 1.5rem;
      cursor: pointer;
      letter-spacing: 0.1em;
    }
    button:hover { opacity: 0.85; }
    #status { color: var(--dim); font-size: 0.75rem; margin-top: 0.5rem; }
  </style>
</head>
<body>
  <header>
    <h1>Ἡ Πυθία</h1>
    <p>Oracle de Delphes — Système de divination contemporain</p>
  </header>

  <div id="console">
    <span class="oracle">L'Oracle est en éveil. Posez votre question.</span>
  </div>

  <form id="form" autocomplete="off">
    <input type="text" id="question" placeholder="Posez votre question à l'Oracle…" maxlength="500">
    <button type="submit">▶ Consulter</button>
  </form>
  <div id="status"></div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.6.0/socket.io.min.js"></script>
  <script>
    const socket   = io();
    const consoleEl = document.getElementById("console");
    const form     = document.getElementById("form");
    const input    = document.getElementById("question");
    const status   = document.getElementById("status");

    function appendLine(text, cls) {
      const span = document.createElement("span");
      span.className = cls;
      span.textContent = "\\n" + text;
      consoleEl.appendChild(span);
      consoleEl.scrollTop = consoleEl.scrollHeight;
    }

    socket.on("connect", () => { status.textContent = "⬤ Connecté à l'Oracle."; });
    socket.on("disconnect", () => { status.textContent = "○ Connexion perdue."; });

    socket.on("oracle_response", data => {
      appendLine("\\n[Oracle] " + data.response, "oracle");
      input.disabled = false;
      input.focus();
    });

    form.addEventListener("submit", e => {
      e.preventDefault();
      const q = input.value.trim();
      if (!q) return;
      appendLine("[Vous]   " + q, "user");
      input.value    = "";
      input.disabled = true;
      status.textContent = "L'Oracle consulte…";
      socket.emit("ask_oracle", { question: q });
    });
  </script>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Interface visiteur — terminal oraculaire."""
    return render_template_string(TERMINAL_HTML)


@app.route("/divine", methods=["POST"])
def divine_endpoint():
    """
    Endpoint REST — consultation synchrone.

    Body JSON : {"question": "..."}
    Réponse   : {"response": "...", "question": "..."}
    """
    data = request.get_json(silent=True) or {}
    question = data.get("question", "")

    if not question:
        return jsonify({"error": "Champ 'question' manquant ou vide."}), 400

    response = pythie.divine(question)
    return jsonify({"question": question, "response": response})


@app.route("/health")
def health():
    """Endpoint de supervision — vérifie que l'Oracle est vivant."""
    return jsonify({"status": "alive", "oracle": "Pythie"})


# ---------------------------------------------------------------------------
# WebSocket
# ---------------------------------------------------------------------------

@socketio.on("ask_oracle")
def handle_oracle_request(data):
    """
    Gestion des consultations via WebSocket.

    Payload attendu : {"question": "..."}
    Événement émis  : oracle_response {"response": "..."}
    """
    question = data.get("question", "")
    if not question:
        emit("oracle_response", {"response": "L'Oracle n'entend que le silence."})
        return

    # --- contexte persistant par session Socket.IO ---
    ctx = SESSIONS.get(request.sid)
    if ctx is None:
        ctx = {"consultation_count": 0}
        SESSIONS[request.sid] = ctx

    ctx["consultation_count"] = ctx.get("consultation_count", 0) + 1

    response = pythie.divine(question, context=ctx)
    emit("oracle_response", {"response": response})

    
@socketio.on("connect")
def on_connect():
    SESSIONS[request.sid] = {"consultation_count": 0}

@socketio.on("disconnect")
def on_disconnect():
    SESSIONS.pop(request.sid, None)


# ---------------------------------------------------------------------------
# Point d'entrée
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
