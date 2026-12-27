import os
import sqlite3
from flask import Flask, abort, g, redirect, render_template, request, url_for

PRIORIDADES = ("alta", "media", "baixa")

def create_app(banco=None):
    app = Flask(__name__)
    app.config["BANCO"] = banco or os.getenv("BANCO", "tarefas.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["BANCO"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def fechar(_erro):
        if "db" in g:
            g.pop("db").close()

    with sqlite3.connect(app.config["BANCO"]) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS tarefas(
          id INTEGER PRIMARY KEY,
          titulo TEXT NOT NULL,
          prioridade TEXT NOT NULL CHECK(prioridade IN ('alta','media','baixa')),
          feita INTEGER NOT NULL DEFAULT 0);
        CREATE INDEX IF NOT EXISTS idx_prioridade ON tarefas(prioridade);
        """)

    def pagina(erro=None, status=200):
        filtro = request.args.get("prioridade")
        sql, args = "SELECT * FROM tarefas", ()
        if filtro in PRIORIDADES:
            sql, args = sql + " WHERE prioridade = ?", (filtro,)
        tarefas = db().execute(sql + " ORDER BY feita, id DESC", args).fetchall()
        return render_template("index.html", tarefas=tarefas, erro=erro,
                               filtro=filtro, prioridades=PRIORIDADES), status

    @app.get("/")
    def index():
        return pagina()

    @app.post("/tarefas")
    def criar():
        titulo = request.form.get("titulo", "").strip()
        prioridade = request.form.get("prioridade")
        if not 1 <= len(titulo) <= 120 or prioridade not in PRIORIDADES:
            return pagina("Informe um título de até 120 caracteres e a prioridade.", 400)
        with db() as con:
            con.execute("INSERT INTO tarefas(titulo, prioridade) VALUES (?, ?)", (titulo, prioridade))
        return redirect(url_for("index"))

    @app.post("/tarefas/<int:id>/<acao>")
    def alterar(id, acao):
        comandos = {"alternar": "UPDATE tarefas SET feita = 1 - feita WHERE id = ?",
                    "excluir": "DELETE FROM tarefas WHERE id = ?"}
        if acao not in comandos:
            abort(404)
        with db() as con:
            if con.execute(comandos[acao], (id,)).rowcount == 0:
                abort(404)
        return redirect(url_for("index"))

    return app

app = create_app()
