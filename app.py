import os
from datetime import date, timedelta
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database import conectar, criar_tabelas

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("Configure a variável SECRET_KEY.")

app.permanent_session_lifetime = timedelta(days=30)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

criar_tabelas()


def login_obrigatorio(funcao):
    @wraps(funcao)
    def verificar(*args, **kwargs):
        if "usuario" not in session:
            if request.path.startswith("/api/"):
                return jsonify({"erro": "não autenticado"}), 401
            return redirect(url_for("login"))
        return funcao(*args, **kwargs)

    return verificar


@app.route("/login", methods=["GET", "POST"])
def login():
    erro = None

    if request.method == "POST":
        usuario = request.form["usuario"].strip()
        senha = request.form["senha"]

        conexao = conectar()
        linha = conexao.execute(
            "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)
        ).fetchone()
        conexao.close()

        if linha and check_password_hash(linha["senha_hash"], senha):
            session.permanent = True
            session["usuario"] = linha["usuario"]
            session["perfil"] = linha["perfil"]
            return redirect(url_for("inicio"))

        erro = "Usuário ou senha incorretos."

    return render_template("login.html", erro=erro)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_obrigatorio
def inicio():
    return render_template("index.html")


@app.route("/api/entregas", methods=["GET"])
@login_obrigatorio
def listar_entregas():
    hoje = date.today().isoformat()
    conexao = conectar()
    linhas = conexao.execute(
        "SELECT * FROM entregas WHERE data = ? ORDER BY id", (hoje,)
    ).fetchall()
    conexao.close()
    return jsonify([dict(linha) for linha in linhas])


@app.route("/api/entregas", methods=["POST"])
@login_obrigatorio
def adicionar_entrega():
    dados = request.get_json()
    conexao = conectar()
    conexao.execute(
        "INSERT INTO entregas (endereco, pagamento, taxa, observacao, data) "
        "VALUES (?, ?, ?, ?, ?)",
        (
            dados["endereco"],
            dados["pagamento"],
            dados["taxa"],
            dados.get("observacao", ""),
            date.today().isoformat(),
        ),
    )
    conexao.commit()
    conexao.close()
    return jsonify({"ok": True}), 201


@app.route("/api/entregas/<int:id>", methods=["DELETE"])
@login_obrigatorio
def remover_entrega(id):
    conexao = conectar()
    conexao.execute("DELETE FROM entregas WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()
    return jsonify({"ok": True})


@app.route("/api/diaria", methods=["GET"])
@login_obrigatorio
def ver_diaria():
    conexao = conectar()
    linha = conexao.execute(
        "SELECT valor FROM diarias ORDER BY data DESC LIMIT 1"
    ).fetchone()
    conexao.close()
    valor = linha["valor"] if linha else ""
    return jsonify({"valor": valor})


@app.route("/api/diaria", methods=["PUT"])
@login_obrigatorio
def salvar_diaria():
    dados = request.get_json()
    conexao = conectar()
    conexao.execute(
        "INSERT INTO diarias (data, valor) VALUES (?, ?) "
        "ON CONFLICT(data) DO UPDATE SET valor = excluded.valor",
        (date.today().isoformat(), dados["valor"]),
    )
    conexao.commit()
    conexao.close()
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)