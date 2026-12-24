
import os
from datetime import timedelta
from functools import wraps

from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for
)

from database_novo import (
    criar_tabelas,
    verificar_login,
    tem_permissao,
    cadastrar_cliente,
    cadastrar_endereco,
    consultar_clientes,
    atualizar_cliente,
    consultar_cliente_por_id,
    consultar_endereco_por_id,
    atualizar_endereco
)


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
                return jsonify({"erro": "Não autenticado"}), 401

            return redirect(url_for("login"))

        return funcao(*args, **kwargs)

    return verificar


def permissao_obrigatoria(permissao):
    def decorador(funcao):
        @wraps(funcao)
        def verificar(*args, **kwargs):

            usuario_logado = {
                "perfil": session.get("perfil")
            }

            if not tem_permissao(usuario_logado, permissao):
                abort(403)

            return funcao(*args, **kwargs)

        return verificar

    return decorador


@app.route("/login", methods=["GET", "POST"])
def login():
    erro = None

    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        senha = request.form.get("senha", "")

        usuario_logado = verificar_login(usuario, senha)

        if usuario_logado:
            session.clear()
            session.permanent = True

            session["usuario_id"] = usuario_logado["id"]
            session["usuario"] = usuario_logado["usuario"]
            session["nome"] = usuario_logado["nome"]
            session["perfil"] = usuario_logado["perfil"]

            return redirect(url_for("inicio"))

        erro = "Usuário ou senha incorretos."

    return render_template("login_novo.html", erro=erro)


@app.route("/")
@login_obrigatorio
def inicio():
    return render_template("index_novo.html")

@app.route("/clientes/novo", methods=["GET", "POST"])
@login_obrigatorio
@permissao_obrigatoria("clientes")
def novo_cliente():

    mensagem = None

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        telefone = request.form.get("telefone", "").strip()

        apelido = request.form.get("apelido", "").strip()
        endereco = request.form.get("endereco", "").strip()
        complemento = request.form.get("complemento", "").strip()
        referencia = request.form.get("referencia", "").strip()

        if not nome or not endereco:
            mensagem = "Nome e endereço são obrigatórios."

        else:
            cliente_id = cadastrar_cliente(
                nome,
                telefone or None
            )

            cadastrar_endereco(
                cliente_id,
                apelido,
                endereco,
                complemento,
                referencia
            )

            mensagem = "Cliente cadastrado com sucesso!"

    return render_template(
        "clientes_novo.html",
        mensagem=mensagem
    )

@app.route("/clientes")
@login_obrigatorio
@permissao_obrigatoria("clientes")
def listar_clientes():

    clientes = consultar_clientes()

    return render_template(
        "clientes_lista.html",
        clientes=clientes
    )

@app.route("/clientes/<int:cliente_id>/editar", methods=["GET", "POST"])
@login_obrigatorio
@permissao_obrigatoria("clientes")
def editar_cliente(cliente_id):

    cliente = consultar_cliente_por_id(cliente_id)

    if not cliente:
        abort(404)

    mensagem = None

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        telefone = request.form.get("telefone", "").strip()

        if not nome:
            mensagem = "O nome é obrigatório."
        else:
            atualizar_cliente(cliente_id, nome, telefone or None)
            return redirect(url_for("listar_clientes"))

    return render_template(
        "cliente_editar.html",
        cliente=cliente,
        mensagem=mensagem
    )


@app.route("/clientes/<int:cliente_id>/enderecos/novo", methods=["GET", "POST"])
@login_obrigatorio
@permissao_obrigatoria("clientes")
def novo_endereco(cliente_id):

    cliente = consultar_cliente_por_id(cliente_id)

    if not cliente:
        abort(404)

    mensagem = None

    if request.method == "POST":
        apelido = request.form.get("apelido", "").strip()
        endereco = request.form.get("endereco", "").strip()
        complemento = request.form.get("complemento", "").strip()
        referencia = request.form.get("referencia", "").strip()

        if not endereco:
            mensagem = "O endereço é obrigatório."
        else:
            cadastrar_endereco(
                cliente_id,
                apelido,
                endereco,
                complemento,
                referencia
            )
            return redirect(url_for("listar_clientes"))

    return render_template(
        "endereco_novo.html",
        cliente=cliente,
        mensagem=mensagem
    )


@app.route("/enderecos/<int:endereco_id>/editar", methods=["GET", "POST"])
@login_obrigatorio
@permissao_obrigatoria("clientes")
def editar_endereco(endereco_id):

    endereco_atual = consultar_endereco_por_id(endereco_id)

    if not endereco_atual:
        abort(404)

    cliente = consultar_cliente_por_id(endereco_atual["cliente_id"])

    mensagem = None

    if request.method == "POST":
        apelido = request.form.get("apelido", "").strip()
        endereco = request.form.get("endereco", "").strip()
        complemento = request.form.get("complemento", "").strip()
        referencia = request.form.get("referencia", "").strip()

        if not endereco:
            mensagem = "O endereço é obrigatório."
        else:
            atualizar_endereco(
                endereco_id,
                apelido,
                endereco,
                complemento,
                referencia
            )
            return redirect(url_for("listar_clientes"))

    return render_template(
        "endereco_editar.html",
        cliente=cliente,
        endereco=endereco_atual,
        mensagem=mensagem
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
