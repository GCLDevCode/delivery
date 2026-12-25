import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

NOME_BANCO = "delivery_teste.db"


def conectar():
    conexao = sqlite3.connect(NOME_BANCO)

    # Permite acessar os dados pelo nome das colunas.
    conexao.row_factory = sqlite3.Row

    # Ativa o controle de chaves estrangeiras.
    conexao.execute("PRAGMA foreign_keys = ON")

    return conexao


def criar_tabelas():
    conexao = conectar()

    # Tabela de clientes
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            quantidade_pedidos INTEGER NOT NULL DEFAULT 0,
            ativo INTEGER NOT NULL DEFAULT 1,
            criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabela de endereços
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS enderecos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            apelido TEXT,
            endereco TEXT NOT NULL,
            complemento TEXT,
            referencia TEXT,
            ativo INTEGER NOT NULL DEFAULT 1,
            criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (cliente_id)
                REFERENCES clientes(id)
        )
    """)

    # Tabela de pedidos
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            endereco_id INTEGER,
            endereco_entrega TEXT NOT NULL,
            valor_marmita REAL NOT NULL,
            taxa_entrega REAL NOT NULL,
            status_pagamento TEXT NOT NULL DEFAULT 'pendente',
            forma_pagamento TEXT,
            valor_recebido REAL,
            troco REAL NOT NULL DEFAULT 0,
            data TEXT NOT NULL,
            criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (cliente_id)
                REFERENCES clientes(id),

            FOREIGN KEY (endereco_id)
                REFERENCES enderecos(id)
        )
    """)

    # Adiciona campos de auditoria do pagamento, caso ainda não existam.
    colunas = conexao.execute(
        "PRAGMA table_info(pedidos)"
    ).fetchall()

    nomes_colunas = [coluna["name"] for coluna in colunas]

    if "pagamento_confirmado_por" not in nomes_colunas:
        conexao.execute("""
            ALTER TABLE pedidos
            ADD COLUMN pagamento_confirmado_por TEXT
        """)

    if "pagamento_confirmado_em" not in nomes_colunas:
        conexao.execute("""
            ALTER TABLE pedidos
            ADD COLUMN pagamento_confirmado_em TEXT
        """)

    # Tabela de usuários
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            usuario TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            perfil TEXT NOT NULL,
            ativo INTEGER NOT NULL DEFAULT 1,
            criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conexao.commit()
    conexao.close()


def cadastrar_usuario(nome, usuario, senha, perfil):

    perfis_validos = ["proprietario", "atendente", "motoboy"]

    if perfil not in perfis_validos:
        return "Perfil inválido!"

    senha_hash = generate_password_hash(senha)

    conexao = conectar()

    try:
        conexao.execute("""
            INSERT INTO usuarios (nome, usuario, senha_hash, perfil)
            VALUES (?, ?, ?, ?)
        """, (nome, usuario, senha_hash, perfil))

        conexao.commit()
        return "Usuário cadastrado com sucesso!"

    except sqlite3.IntegrityError:
        return "Esse nome de usuário já está cadastrado!"

    finally:
        conexao.close()


def consultar_usuarios():

    conexao = conectar()

    usuarios = conexao.execute("""
        SELECT id, nome, usuario, perfil, ativo
        FROM usuarios
        ORDER BY id
    """).fetchall()

    conexao.close()

    for usuario in usuarios:
        situacao = "Ativo" if usuario["ativo"] == 1 else "Inativo"

        print(
            f"ID: {usuario['id']} | "
            f"Nome: {usuario['nome']} | "
            f"Login: {usuario['usuario']} | "
            f"Perfil: {usuario['perfil']} | "
            f"Situação: {situacao}"
        )


def verificar_login(usuario, senha):

    conexao = conectar()

    resultado = conexao.execute("""
        SELECT id, nome, usuario, senha_hash, perfil, ativo
        FROM usuarios
        WHERE usuario = ?
    """, (usuario,)).fetchone()

    conexao.close()

    if resultado is None:
        return None

    if resultado["ativo"] != 1:
        return None

    if check_password_hash(resultado["senha_hash"], senha):
        return {
            "id": resultado["id"],
            "nome": resultado["nome"],
            "usuario": resultado["usuario"],
            "perfil": resultado["perfil"]
        }

    return None


def tem_permissao(usuario_logado, permissao):

    permissoes = {
        "proprietario": [
            "clientes",
            "pedidos",
            "entregas",
            "financeiro",
            "usuarios"
        ],

        "atendente": [
            "clientes",
            "pedidos",
            "entregas"
        ],

        "motoboy": [
            "entregas"
        ]
    }

    if usuario_logado is None:
        return False

    perfil = usuario_logado["perfil"]

    return permissao in permissoes.get(perfil, [])


def conferir_tabelas():
    conexao = conectar()

    tabelas = conexao.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    for tabela in tabelas:
        print("Tabela encontrada:", tabela["name"])

    conexao.close()


def cadastrar_cliente(nome, telefone):
    conexao = conectar()

    # Remove espaços extras do telefone.
    if telefone:
        telefone = telefone.strip()

        # Se ficou vazio, considera como não informado.
        if not telefone:
            telefone = None

    # Só procura um cliente existente se houver telefone.
    if telefone:
        cliente = conexao.execute("""
            SELECT id
            FROM clientes
            WHERE telefone = ?
        """, (telefone,)).fetchone()

        # Se encontrou, reutiliza o ID existente.
        if cliente:
            conexao.close()
            return cliente["id"]

    # Cadastra um novo cliente.
    cursor = conexao.execute("""
        INSERT INTO clientes (nome, telefone)
        VALUES (?, ?)
    """, (nome.strip(), telefone))

    cliente_id = cursor.lastrowid

    conexao.commit()
    conexao.close()

    return cliente_id


def cadastrar_endereco(cliente_id, apelido, endereco, complemento="", referencia=""):
    conexao = conectar()

    # Verifica se esse endereço já existe para o cliente.
    existente = conexao.execute("""
        SELECT id
        FROM enderecos
        WHERE cliente_id = ?
        AND endereco = ?
        AND apelido = ?
    """, (cliente_id, endereco, apelido)).fetchone()

    if existente:
        conexao.close()
        return

    conexao.execute("""
        INSERT INTO enderecos (
            cliente_id, apelido, endereco, complemento, referencia
        )
        VALUES (?, ?, ?, ?, ?)
    """, (cliente_id, apelido, endereco, complemento, referencia))

    conexao.commit()
    conexao.close()


def cadastrar_pedido(
    cliente_id,
    endereco_id,
    endereco_entrega,
    valor_marmita,
    taxa_entrega,
    status_pagamento="pendente",
    forma_pagamento=None
):
    conexao = conectar()

    cursor = conexao.execute("""
        INSERT INTO pedidos (
            cliente_id,
            endereco_id,
            endereco_entrega,
            valor_marmita,
            taxa_entrega,
            status_pagamento,
            forma_pagamento,
            data
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, DATE('now', 'localtime'))
    """, (
        cliente_id,
        endereco_id,
        endereco_entrega,
        valor_marmita,
        taxa_entrega,
        status_pagamento,
        forma_pagamento
    ))

    pedido_id = cursor.lastrowid

    conexao.execute("""
        UPDATE clientes
        SET quantidade_pedidos = (
            SELECT COUNT(*)
            FROM pedidos
            WHERE cliente_id = ?
        )
        WHERE id = ?
    """, (cliente_id, cliente_id))

    conexao.commit()
    conexao.close()

    return pedido_id


def registrar_pagamento(pedido_id, codigo, valor_entregue=None):
    conexao = conectar()

    pedido = conexao.execute("""
        SELECT valor_marmita, taxa_entrega, status_pagamento
        FROM pedidos
        WHERE id = ?
    """, (pedido_id,)).fetchone()

    if pedido is None:
        conexao.close()
        return "Pedido não encontrado."

    if pedido["status_pagamento"] == "pago":
        conexao.close()
        return "Este pedido já está pago."

    formas = {
        "C": "cartao",
        "P": "pix",
        "D": "dinheiro"
    }

    if codigo not in formas:
        conexao.close()
        return "Código inválido. Use C, P ou D."

    total = pedido["valor_marmita"] + pedido["taxa_entrega"]
    forma_pagamento = formas[codigo]

    if codigo == "D":
        if valor_entregue is None or valor_entregue < total:
            conexao.close()
            return "Valor em dinheiro insuficiente."

        valor_recebido = valor_entregue
        troco = valor_entregue - total

    else:
        valor_recebido = total
        troco = 0

    conexao.execute("""
        UPDATE pedidos
        SET status_pagamento = 'pago',
            forma_pagamento = ?,
            valor_recebido = ?,
            troco = ?
        WHERE id = ?
    """, (
        forma_pagamento,
        valor_recebido,
        troco,
        pedido_id
    ))

    conexao.commit()
    conexao.close()

    return "Pagamento registrado com sucesso!"


def atualizar_contadores():
    conexao = conectar()

    conexao.execute("""
        UPDATE clientes
        SET quantidade_pedidos = (
            SELECT COUNT(*)
            FROM pedidos
            WHERE pedidos.cliente_id = clientes.id
        )
    """)

    conexao.commit()
    conexao.close()


def consultar_enderecos(cliente_id):
    conexao = conectar()

    resultados = conexao.execute("""
        SELECT id, apelido, endereco
        FROM enderecos
        WHERE cliente_id = ?
    """, (cliente_id,)).fetchall()

    for linha in resultados:
        print(
            "ID:", linha["id"],
            "|", linha["apelido"],
            "|", linha["endereco"]
        )

    conexao.close()


def atualizar_cliente(cliente_id, novo_nome, novo_telefone):
    conexao = conectar()

    resultado = conexao.execute("""
        UPDATE clientes
        SET nome = ?, telefone = ?
        WHERE id = ?
    """, (novo_nome, novo_telefone, cliente_id))

    conexao.commit()
    conexao.close()

    return resultado.rowcount


def consultar_clientes():
    conexao = conectar()

    resultados = conexao.execute("""
        SELECT
            clientes.id,
            clientes.nome,
            clientes.telefone,
            clientes.quantidade_pedidos,
            enderecos.id AS endereco_id,
            enderecos.apelido,
            enderecos.endereco,
            enderecos.complemento,
            enderecos.referencia
        FROM clientes
        LEFT JOIN enderecos
            ON clientes.id = enderecos.cliente_id
        ORDER BY clientes.id, enderecos.id
    """).fetchall()

    conexao.close()

    clientes = {}

    for linha in resultados:
        cliente_id = linha["id"]

        if cliente_id not in clientes:
            clientes[cliente_id] = {
                "id": cliente_id,
                "nome": linha["nome"],
                "telefone": linha["telefone"],
                "quantidade_pedidos": linha["quantidade_pedidos"],
                "enderecos": []
            }

        if linha["endereco_id"] is not None:
            clientes[cliente_id]["enderecos"].append({
                "id": linha["endereco_id"],
                "apelido": linha["apelido"],
                "endereco": linha["endereco"],
                "complemento": linha["complemento"],
                "referencia": linha["referencia"]
            })

    return list(clientes.values())


def consultar_pedidos():
    conexao = conectar()

    resultados = conexao.execute("""
        SELECT
            pedidos.id,
            pedidos.cliente_id,
            clientes.nome,
            pedidos.endereco_entrega,
            pedidos.valor_marmita,
            pedidos.taxa_entrega,
            pedidos.status_pagamento,
            pedidos.forma_pagamento,
            pedidos.valor_recebido,
            pedidos.troco,
            pedidos.pagamento_confirmado_por,
            pedidos.pagamento_confirmado_em,
            pedidos.data
        FROM pedidos
        INNER JOIN clientes
            ON pedidos.cliente_id = clientes.id
        ORDER BY pedidos.id DESC
    """).fetchall()

    pedidos = []

    for pedido in resultados:
        item = dict(pedido)
        item["total"] = (
            item["valor_marmita"] + item["taxa_entrega"]
        )
        pedidos.append(item)

    conexao.close()

    return pedidos





def consultar_entregas_motoboy():
    conexao = conectar()

    resultados = conexao.execute("""
        SELECT
            pedidos.id,
            clientes.nome,
            pedidos.endereco_entrega,
            pedidos.valor_marmita,
            pedidos.taxa_entrega,
            pedidos.status_pagamento,
            pedidos.valor_recebido,
            pedidos.troco,
            pedidos.pagamento_confirmado_por
        FROM pedidos
        INNER JOIN clientes
            ON pedidos.cliente_id = clientes.id
        ORDER BY pedidos.id
    """).fetchall()

    entregas = []

    for pedido in resultados:
        item = dict(pedido)

        item["total"] = (
            item["valor_marmita"] + item["taxa_entrega"]
        )

        entregas.append(item)

    conexao.close()

    return entregas


def consultar_cliente_por_id(cliente_id):
    conexao = conectar()

    cliente = conexao.execute("""
        SELECT id, nome, telefone
        FROM clientes
        WHERE id = ?
    """, (cliente_id,)).fetchone()

    conexao.close()
    return cliente


def consultar_endereco_por_id(endereco_id):
    conexao = conectar()

    endereco = conexao.execute("""
        SELECT *
        FROM enderecos
        WHERE id = ?
    """, (endereco_id,)).fetchone()

    conexao.close()
    return endereco


def atualizar_endereco(endereco_id, apelido, endereco, complemento, referencia):
    conexao = conectar()

    resultado = conexao.execute("""
        UPDATE enderecos
        SET apelido = ?,
            endereco = ?,
            complemento = ?,
            referencia = ?
        WHERE id = ?
    """, (apelido, endereco, complemento, referencia, endereco_id))

    conexao.commit()
    conexao.close()

    return resultado.rowcount


def confirmar_pagamento_antecipado(pedido_id, forma_pagamento, usuario):
    formas_validas = ("dinheiro", "pix", "cartao")

    if forma_pagamento not in formas_validas:
        return "Forma de pagamento inválida."

    conexao = conectar()

    try:
        pedido = conexao.execute("""
            SELECT valor_marmita, taxa_entrega, status_pagamento
            FROM pedidos
            WHERE id = ?
        """, (pedido_id,)).fetchone()

        if pedido is None:
            return "Pedido não encontrado."

        if pedido["status_pagamento"] == "pago":
            return "Este pedido já está pago."

        total = pedido["valor_marmita"] + pedido["taxa_entrega"]

        conexao.execute("""
            UPDATE pedidos
            SET status_pagamento = 'pago',
                forma_pagamento = ?,
                valor_recebido = ?,
                troco = 0,
                pagamento_confirmado_por = ?,
                pagamento_confirmado_em = DATETIME('now', 'localtime')
            WHERE id = ?
              AND status_pagamento = 'pendente'
        """, (forma_pagamento, total, usuario, pedido_id))

        conexao.commit()
        return "Pagamento antecipado confirmado com sucesso!"

    finally:
        conexao.close()


if __name__ == "__main__":
    criar_tabelas()

    print("Banco de testes conectado!")

    conferir_tabelas()

    print("\nClientes cadastrados:")
    consultar_clientes()

    print("\nPedidos cadastrados:")
    consultar_pedidos()

    print("\nLista do motoboy:")
    consultar_entregas_motoboy()

    print("\nUsuários cadastrados:")
    consultar_usuarios()