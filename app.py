from datetime import date
from flask import Flask, jsonify, render_template, request
from database import conectar, criar_tabelas

app = Flask(__name__)

criar_tabelas()


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/api/entregas", methods=["GET"])
def listar_entregas():
    hoje = date.today().isoformat()
    conexao = conectar()
    linhas = conexao.execute(
        "SELECT * FROM entregas WHERE data = ? ORDER BY id", (hoje,)
    ).fetchall()
    conexao.close()
    return jsonify([dict(linha) for linha in linhas])


@app.route("/api/entregas", methods=["POST"])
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
def remover_entrega(id):
    conexao = conectar()
    conexao.execute("DELETE FROM entregas WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()
    return jsonify({"ok": True})


@app.route("/api/diaria", methods=["GET"])
def ver_diaria():
    conexao = conectar()
    linha = conexao.execute(
        "SELECT valor FROM diarias ORDER BY data DESC LIMIT 1"
    ).fetchone()
    conexao.close()
    valor = linha["valor"] if linha else ""
    return jsonify({"valor": valor})


@app.route("/api/diaria", methods=["PUT"])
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
    app.run(debug=True)