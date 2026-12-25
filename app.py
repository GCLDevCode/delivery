import os
from datetime import timedelta, date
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

from database import (
    criar_tabelas,
    verificar_login,
    tem_permissao,
    cadastrar_cliente,
    cadastrar_endereco,
    consultar_clientes,
    atualizar_cliente,
    consultar_cliente_por_id,
    consultar_endereco_por_id,
    consultar_enderecos,
    atualizar_endereco,
    cadastrar_pedido,
    consultar_pedidos,
    consultar_pedido_por_id,
    atualizar_pedido,
    consultar_entregas_motoboy,
    registrar_pagamento,
    confirmar_pagamento_antecipado,
    cadastrar_entrega_extra,
    consultar_entregas_extras,
    resumir_entregas_extras,
    consultar_motoboys,
    cadastrar_usuario,
    consultar_usuarios,
    desativar_usuario,
    reativar_usuario,
    editar_usuario,
    desativar_cliente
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

@app.route("/pedidos/novo", methods=["GET", "POST"])
@login_obrigatorio
@permissao_obrigatoria("pedidos")
def novo_pedido():

    clientes = consultar_clientes()
    mensagem = None

    if request.method == "POST":

        try:
            cliente_id = int(request.form.get("cliente_id"))
            endereco_id = int(request.form.get("endereco_id"))
            valor_marmita = float(
                request.form.get("valor_marmita", "").replace(",", ".")
            )
            taxa_entrega = float(
                request.form.get("taxa_entrega", "").replace(",", ".")
            )
        except (ValueError, TypeError):
            abort(400)

        cliente = consultar_cliente_por_id(cliente_id)
        endereco = consultar_endereco_por_id(endereco_id)

        if not cliente or not endereco:
            abort(400)

        if endereco["cliente_id"] != cliente_id:
            abort(400)

        if valor_marmita < 0 or taxa_entrega < 0:
            mensagem = "Os valores não podem ser negativos."

        else:
            status_pagamento = request.form.get("status_pagamento")
            forma_pagamento = None

            if status_pagamento == "pago":
                forma_pagamento = request.form.get("forma_pagamento")

                if forma_pagamento not in ("dinheiro", "pix", "cartao"):
                    mensagem = "Selecione a forma de pagamento."

            elif status_pagamento == "pendente":
                # Pedido pendente não possui pagamento confirmado.
                forma_pagamento = None

            else:
                mensagem = "Situação de pagamento inválida."

            if not mensagem:
                endereco_entrega = endereco["endereco"]

                if endereco["complemento"]:
                    endereco_entrega += " - " + endereco["complemento"]

                if endereco["referencia"]:
                    endereco_entrega += " - Referência: " + endereco["referencia"]

                cadastrar_pedido(
                    cliente_id,
                    endereco_id,
                    endereco_entrega,
                    valor_marmita,
                    taxa_entrega,
                    status_pagamento,
                    forma_pagamento
                )

                return redirect(url_for("listar_pedidos"))

    return render_template(
        "pedido_novo.html",
        clientes=clientes,
        mensagem=mensagem
    )


@app.route("/pedidos/<int:pedido_id>/editar", methods=["GET", "POST"])
@login_obrigatorio
@permissao_obrigatoria("pedidos")
def editar_pedido(pedido_id):

    pedido = consultar_pedido_por_id(pedido_id)

    if not pedido:
        abort(404)

    clientes = consultar_clientes()
    enderecos = consultar_enderecos(pedido["cliente_id"])
    mensagem = None

    if request.method == "POST":

        try:
            cliente_id = int(request.form.get("cliente_id"))
            endereco_id = int(request.form.get("endereco_id"))
        except (ValueError, TypeError):
            abort(400)

        cliente = consultar_cliente_por_id(cliente_id)
        endereco = consultar_endereco_por_id(endereco_id)

        if not cliente or not endereco:
            abort(400)

        if endereco["cliente_id"] != cliente_id:
            abort(400)

        valor_marmita = None
        taxa_entrega = None

        if pedido["status_pagamento"] != "pago":
            try:
                valor_marmita = float(
                    request.form.get("valor_marmita", "").replace(",", ".")
                )
                taxa_entrega = float(
                    request.form.get("taxa_entrega", "").replace(",", ".")
                )
            except (ValueError, TypeError):
                mensagem = "Informe valores válidos para o pedido."

            if not mensagem and (valor_marmita < 0 or taxa_entrega < 0):
                mensagem = "Os valores não podem ser negativos."

        if not mensagem:
            endereco_entrega = endereco["endereco"]

            if endereco["complemento"]:
                endereco_entrega += " - " + endereco["complemento"]

            if endereco["referencia"]:
                endereco_entrega += " - Referência: " + endereco["referencia"]

            mensagem = atualizar_pedido(
                pedido_id,
                cliente_id,
                endereco_id,
                endereco_entrega,
                valor_marmita,
                taxa_entrega
            )

            if mensagem == "Pedido atualizado com sucesso!":
                return redirect(url_for("listar_pedidos"))

        pedido = consultar_pedido_por_id(pedido_id)
        clientes = consultar_clientes()
        enderecos = consultar_enderecos(pedido["cliente_id"])

    return render_template(
        "pedido_editar.html",
        pedido=pedido,
        clientes=clientes,
        enderecos=enderecos,
        mensagem=mensagem
    )


@app.route("/pedidos")
@login_obrigatorio
@permissao_obrigatoria("pedidos")
def listar_pedidos():

    pedidos = consultar_pedidos()

    return render_template(
        "pedidos_lista.html",
        pedidos=pedidos
    )


@app.route("/pedidos/<int:pedido_id>/confirmar-pagamento", methods=["POST"])
@login_obrigatorio
@permissao_obrigatoria("pedidos")
def confirmar_pagamento(pedido_id):

    forma_pagamento = request.form.get("forma_pagamento", "")

    resultado = confirmar_pagamento_antecipado(
        pedido_id,
        forma_pagamento,
        session.get("usuario")
    )

    if resultado == "Pagamento antecipado confirmado com sucesso!":
        return redirect(url_for("listar_pedidos"))

    pedidos = consultar_pedidos()

    return render_template(
        "pedidos_lista.html",
        pedidos=pedidos,
        mensagem=resultado
    )


@app.route("/entregas")
@login_obrigatorio
@permissao_obrigatoria("entregas")
def listar_entregas():

    entregas = consultar_entregas_motoboy()

    return render_template(
        "entregas_motoboy.html",
        entregas=entregas,
        mensagem=None
    )


@app.route("/entregas/<int:pedido_id>/pagamento", methods=["POST"])
@login_obrigatorio
@permissao_obrigatoria("entregas")
def pagar_entrega(pedido_id):

    codigo = request.form.get("codigo", "").upper()
    valor_entregue = None

    if codigo == "D":
        try:
            valor_entregue = float(
                request.form.get("valor_entregue", "").replace(",", ".")
            )
        except (ValueError, TypeError):
            entregas = consultar_entregas_motoboy()
            return render_template(
                "entregas_motoboy.html",
                entregas=entregas,
                mensagem="Informe um valor válido recebido em dinheiro."
            )

    resultado = registrar_pagamento(
        pedido_id,
        codigo,
        valor_entregue
    )

    if resultado == "Pagamento registrado com sucesso!":
        return redirect(url_for("listar_entregas"))

    entregas = consultar_entregas_motoboy()

    return render_template(
        "entregas_motoboy.html",
        entregas=entregas,
        mensagem=resultado
    )


@app.route("/entregas-extras", methods=["GET", "POST"])
@login_obrigatorio
def registrar_entrega_extra_rota():

    # Somente motoboys podem registrar suas próprias entregas.
    if session.get("perfil") != "motoboy":
        abort(403)

    mensagem = None

    if request.method == "POST":

        tipo = request.form.get("tipo", "")
        
        try:
            taxa_entrega = float(
                request.form.get("taxa_entrega", "").replace(",", ".")
            )

            valor_recebido = float(
                request.form.get("valor_recebido", "0").replace(",", ".")
            )

        except (ValueError, TypeError):
            mensagem = "Informe valores válidos."

        else:
            if taxa_entrega < 0 or valor_recebido < 0:
                mensagem = "Os valores não podem ser negativos."
            else:
                mensagem = cadastrar_entrega_extra(
                    session["usuario_id"],
                    tipo,
                    taxa_entrega,
                    valor_recebido
                )

                if mensagem == "Entrega extra registrada com sucesso!":
                    return redirect(url_for("relatorio_motoboy"))

    return render_template(
        "entrega_extra.html",
        mensagem=mensagem
    )


@app.route("/relatorios/motoboys")
@login_obrigatorio
@permissao_obrigatoria("relatorios")
def relatorio_motoboy():

    data_selecionada = request.args.get(
        "data",
        date.today().isoformat()
    )

    # Motoboy só consulta o próprio relatório.
    if session.get("perfil") == "motoboy":
        motoboy_id = session["usuario_id"]
        motoboys = []

    # Proprietário pode escolher qualquer motoboy.
    elif session.get("perfil") == "proprietario":
        motoboys = consultar_motoboys()

        try:
            motoboy_id = int(request.args.get("motoboy_id", "0"))
        except ValueError:
            motoboy_id = 0

        ids_validos = [m["id"] for m in motoboys]

        if motoboy_id not in ids_validos:
            motoboy_id = None

    else:
        abort(403)

    entregas = consultar_entregas_extras(
        data_selecionada,
        motoboy_id
    )

    resumo = resumir_entregas_extras(
        data_selecionada,
        motoboy_id
    )

    return render_template(
        "relatorio_motoboy.html",
        entregas=entregas,
        resumo=resumo,
        motoboys=motoboys,
        motoboy_id=motoboy_id,
        data_selecionada=data_selecionada
    )



@app.route("/usuarios", methods=["GET"])
@login_obrigatorio
@permissao_obrigatoria("usuarios")
def listar_usuarios():

    usuarios = consultar_usuarios()

    return render_template(
        "usuarios_lista.html",
        usuarios=usuarios
    )



@app.route("/usuarios/novo", methods=["GET", "POST"])
@login_obrigatorio
@permissao_obrigatoria("usuarios")
def novo_usuario():

    mensagem = None

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        usuario = request.form.get("usuario", "").strip()
        senha = request.form.get("senha", "")
        perfil = request.form.get("perfil", "")

        # Atendente só pode cadastrar motoboy.
        if session.get("perfil") == "atendente":
            perfis_permitidos = ("motoboy",)

        # Proprietário pode cadastrar todos os perfis.
        elif session.get("perfil") == "proprietario":
            perfis_permitidos = (
                "proprietario",
                "atendente",
                "motoboy"
            )
        else:
            abort(403)

        if not nome or not usuario or not senha:
            mensagem = "Preencha todos os campos."

        elif len(senha) < 8:
            mensagem = "A senha deve ter pelo menos 8 caracteres."

        elif perfil not in perfis_permitidos:
            mensagem = "Você não tem permissão para cadastrar esse perfil."

        else:
            mensagem = cadastrar_usuario(
                nome,
                usuario,
                senha,
                perfil
            )

            if mensagem == "Usuário cadastrado com sucesso!":
                return redirect(url_for("listar_usuarios"))

    return render_template(
        "usuario_novo.html",
        mensagem=mensagem
    )


@app.route("/usuarios/<int:usuario_id>/desativar", methods=["POST"])
@login_obrigatorio
def desativar_usuario_rota(usuario_id):

    # Somente o proprietário pode desativar contas.
    if session.get("perfil") != "proprietario":
        abort(403)

    mensagem = desativar_usuario(
        usuario_id,
        session["usuario_id"]
    )

    return redirect(url_for("listar_usuarios"))


@app.route("/usuarios/<int:usuario_id>/reativar", methods=["POST"])
@login_obrigatorio
def reativar_usuario_rota(usuario_id):

    # Somente o proprietário pode reativar contas.
    if session.get("perfil") != "proprietario":
        abort(403)

    mensagem = reativar_usuario(usuario_id)

    return redirect(url_for("listar_usuarios"))


@app.route("/usuarios/<int:usuario_id>/editar", methods=["GET", "POST"])
@login_obrigatorio
def editar_usuario_rota(usuario_id):

    perfil_logado = session.get("perfil")
    usuario_logado_id = session.get("usuario_id")

    # Proprietário pode editar qualquer conta.
    # Atendente e motoboy só podem editar a própria conta.
    if perfil_logado != "proprietario" and usuario_id != usuario_logado_id:
        abort(403)

    usuarios = consultar_usuarios()

    usuario_atual = next(
        (u for u in usuarios if u["id"] == usuario_id),
        None
    )

    if not usuario_atual:
        abort(404)

    mensagem = None

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        login = request.form.get("usuario", "").strip()
        senha = request.form.get("senha", "")

        # Somente proprietário pode alterar o perfil de OUTROS usuários.
        # O proprietário não pode alterar o próprio perfil.
        if perfil_logado == "proprietario" and usuario_id != usuario_logado_id:

            perfil = request.form.get("perfil", "")

            if perfil not in ("proprietario", "atendente", "motoboy"):
                mensagem = "Selecione um perfil válido."

        else:
            perfil = None

        if not nome or not login:
            mensagem = "Nome e login são obrigatórios."

        if not mensagem:
            mensagem = editar_usuario(
                usuario_id,
                nome,
                login,
                senha or None,
                perfil
            )

        if mensagem == "Usuário atualizado com sucesso!":

            # Atualiza os dados da própria sessão.
            if usuario_id == usuario_logado_id:
                session["nome"] = nome
                session["usuario"] = login

            return redirect(url_for("inicio"))

    return render_template(
        "usuario_editar.html",
        usuario=usuario_atual,
        mensagem=mensagem
    )


@app.route("/clientes/<int:cliente_id>/excluir", methods=["POST"])
@login_obrigatorio
@permissao_obrigatoria("clientes")
def excluir_cliente(cliente_id):

    mensagem = desativar_cliente(cliente_id)

    return redirect(url_for("listar_clientes"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)