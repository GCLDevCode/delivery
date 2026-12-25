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

     # Tabela de entregas extras feitas pelos motoboys
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS entregas_extras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            motoboy_id INTEGER NOT NULL,
            tipo TEXT NOT NULL CHECK (
                tipo IN ('dinheiro', 'cartao', 'so_entrega')
            ),
            taxa_entrega REAL NOT NULL CHECK (taxa_entrega >= 0),
            valor_recebido REAL NOT NULL DEFAULT 0,
            data TEXT NOT NULL,
            criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (motoboy_id)
                REFERENCES usuarios(id)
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
    """Retorna todos os usuários, sem expor as senhas."""

    conexao = conectar()

    usuarios = conexao.execute("""
        SELECT id, nome, usuario, perfil, ativo, criado_em
        FROM usuarios
        ORDER BY ativo DESC, nome
    """).fetchall()

    conexao.close()

    return [dict(usuario) for usuario in usuarios]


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
            "usuarios",
            "relatorios"
        ],

        "atendente": [
            "clientes",
            "pedidos",
            "entregas",
            "usuarios"
        ],

        "motoboy": [
            "entregas",
            "relatorios"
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
            AND ativo = 1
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

    try:
        resultados = conexao.execute("""
            SELECT id, apelido, endereco, complemento, referencia
            FROM enderecos
            WHERE cliente_id = ?
            ORDER BY id
        """, (cliente_id,)).fetchall()

        return [dict(endereco) for endereco in resultados]

    finally:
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
            AND enderecos.ativo = 1

        WHERE clientes.ativo = 1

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


def consultar_pedido_por_id(pedido_id):
    conexao = conectar()

    try:
        pedido = conexao.execute("""
            SELECT
                pedidos.*,
                clientes.nome
            FROM pedidos
            INNER JOIN clientes
                ON pedidos.cliente_id = clientes.id
            WHERE pedidos.id = ?
        """, (pedido_id,)).fetchone()

        return dict(pedido) if pedido else None

    finally:
        conexao.close()


def atualizar_pedido(
    pedido_id,
    cliente_id,
    endereco_id,
    endereco_entrega,
    valor_marmita=None,
    taxa_entrega=None
):
    conexao = conectar()

    try:
        pedido = conexao.execute("""
            SELECT cliente_id, status_pagamento
            FROM pedidos
            WHERE id = ?
        """, (pedido_id,)).fetchone()

        if pedido is None:
            return "Pedido não encontrado."

        cliente = conexao.execute("""
            SELECT id
            FROM clientes
            WHERE id = ?
        """, (cliente_id,)).fetchone()

        if cliente is None:
            return "Cliente não encontrado."

        endereco = conexao.execute("""
            SELECT id
            FROM enderecos
            WHERE id = ?
              AND cliente_id = ?
        """, (endereco_id, cliente_id)).fetchone()

        if endereco is None:
            return "Endereço não pertence ao cliente selecionado."

        if pedido["status_pagamento"] == "pago":

            conexao.execute("""
                UPDATE pedidos
                SET cliente_id = ?,
                    endereco_id = ?,
                    endereco_entrega = ?
                WHERE id = ?
            """, (
                cliente_id,
                endereco_id,
                endereco_entrega,
                pedido_id
            ))

        else:
            if valor_marmita is None or taxa_entrega is None:
                return "Informe os valores do pedido."

            if valor_marmita < 0 or taxa_entrega < 0:
                return "Os valores não podem ser negativos."

            conexao.execute("""
                UPDATE pedidos
                SET cliente_id = ?,
                    endereco_id = ?,
                    endereco_entrega = ?,
                    valor_marmita = ?,
                    taxa_entrega = ?
                WHERE id = ?
            """, (
                cliente_id,
                endereco_id,
                endereco_entrega,
                valor_marmita,
                taxa_entrega,
                pedido_id
            ))

        cliente_anterior = pedido["cliente_id"]

        for id_cliente in set((cliente_anterior, cliente_id)):
            conexao.execute("""
                UPDATE clientes
                SET quantidade_pedidos = (
                    SELECT COUNT(*)
                    FROM pedidos
                    WHERE cliente_id = ?
                )
                WHERE id = ?
            """, (id_cliente, id_cliente))

        conexao.commit()
        return "Pedido atualizado com sucesso!"

    finally:
        conexao.close()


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


def consultar_motoboys():
    """Retorna todos os motoboys ativos para o proprietário."""
    conexao = conectar()

    motoboys = conexao.execute("""
        SELECT id, nome
        FROM usuarios
        WHERE perfil = 'motoboy'
          AND ativo = 1
        ORDER BY nome
    """).fetchall()

    conexao.close()

    return [dict(motoboy) for motoboy in motoboys]


def cadastrar_entrega_extra(
    motoboy_id,
    tipo,
    taxa_entrega,
    valor_recebido
):
    """Registra uma entrega extra vinculada ao motoboy."""

    tipos_validos = ("dinheiro", "cartao", "so_entrega")

    if tipo not in tipos_validos:
        return "Tipo de entrega inválido."

    if taxa_entrega < 0 or valor_recebido < 0:
        return "Os valores não podem ser negativos."

    if tipo == "so_entrega":
        valor_recebido = 0

    conexao = conectar()

    try:
        motoboy = conexao.execute("""
            SELECT id
            FROM usuarios
            WHERE id = ?
              AND perfil = 'motoboy'
              AND ativo = 1
        """, (motoboy_id,)).fetchone()

        if motoboy is None:
            return "Motoboy não encontrado ou inativo."

        conexao.execute("""
            INSERT INTO entregas_extras (
                motoboy_id,
                tipo,
                taxa_entrega,
                valor_recebido,
                data
            )
            VALUES (?, ?, ?, ?, DATE('now', 'localtime'))
        """, (
            motoboy_id,
            tipo,
            taxa_entrega,
            valor_recebido
        ))

        conexao.commit()
        return "Entrega extra registrada com sucesso!"

    finally:
        conexao.close()


def consultar_entregas_extras(data, motoboy_id=None):
    """Consulta as entregas extras de um dia."""

    conexao = conectar()

    consulta = """
        SELECT
            entregas_extras.id,
            entregas_extras.motoboy_id,
            usuarios.nome AS motoboy,
            entregas_extras.tipo,
            entregas_extras.taxa_entrega,
            entregas_extras.valor_recebido,
            entregas_extras.data,
            entregas_extras.criado_em
        FROM entregas_extras
        INNER JOIN usuarios
            ON entregas_extras.motoboy_id = usuarios.id
        WHERE entregas_extras.data = ?
    """

    parametros = [data]

    if motoboy_id is not None:
        consulta += " AND entregas_extras.motoboy_id = ?"
        parametros.append(motoboy_id)

    consulta += " ORDER BY entregas_extras.id DESC"

    resultados = conexao.execute(
        consulta,
        parametros
    ).fetchall()

    conexao.close()

    return [dict(item) for item in resultados]


def resumir_entregas_extras(data, motoboy_id=None):
    """Calcula os totais das entregas extras do dia."""

    conexao = conectar()

    consulta = """
        SELECT
            COUNT(*) AS quantidade,
            COALESCE(SUM(taxa_entrega), 0) AS total_taxas,

            COALESCE(SUM(
                CASE WHEN tipo = 'dinheiro'
                THEN valor_recebido ELSE 0 END
            ), 0) AS recebido_dinheiro,

            COALESCE(SUM(
                CASE WHEN tipo = 'cartao'
                THEN valor_recebido ELSE 0 END
            ), 0) AS recebido_cartao,

            COALESCE(SUM(valor_recebido), 0) AS total_recebido

        FROM entregas_extras
        WHERE data = ?
    """

    parametros = [data]

    if motoboy_id is not None:
        consulta += " AND motoboy_id = ?"
        parametros.append(motoboy_id)

    resumo = conexao.execute(
        consulta,
        parametros
    ).fetchone()

    conexao.close()

    return dict(resumo)



def editar_usuario(usuario_id, nome, usuario, senha=None, perfil=None):
    """Atualiza os dados de uma conta sem apagar seu histórico."""

    nome = nome.strip()
    usuario = usuario.strip()

    if not nome or not usuario:
        return "Nome e login são obrigatórios."

    if senha and len(senha) < 8:
        return "A senha deve ter pelo menos 8 caracteres."

    perfis_validos = ("proprietario", "atendente", "motoboy")

    conexao = conectar()

    try:
        existente = conexao.execute("""
            SELECT id FROM usuarios WHERE id = ?
        """, (usuario_id,)).fetchone()

        if existente is None:
            return "Usuário não encontrado."

        if perfil is not None and perfil not in perfis_validos:
            return "Perfil inválido."

        campos = ["nome = ?", "usuario = ?"]
        valores = [nome, usuario]

        if senha:
            campos.append("senha_hash = ?")
            valores.append(generate_password_hash(senha))

        if perfil is not None:
            campos.append("perfil = ?")
            valores.append(perfil)

        valores.append(usuario_id)

        conexao.execute(
            f"UPDATE usuarios SET {', '.join(campos)} WHERE id = ?",
            valores
        )

        conexao.commit()
        return "Usuário atualizado com sucesso!"

    except sqlite3.IntegrityError:
        return "Esse nome de usuário já está cadastrado."

    finally:
        conexao.close()



def desativar_usuario(usuario_id, usuario_logado_id):
    """Desativa um usuário sem apagar seu histórico."""

    if usuario_id == usuario_logado_id:
        return "Você não pode desativar sua própria conta."

    conexao = conectar()

    try:
        usuario = conexao.execute("""
            SELECT id, perfil, ativo
            FROM usuarios
            WHERE id = ?
        """, (usuario_id,)).fetchone()

        if usuario is None:
            return "Usuário não encontrado."

        if usuario["ativo"] == 0:
            return "Este usuário já está inativo."

        # Impede desativar o último proprietário ativo.
        if usuario["perfil"] == "proprietario":
            quantidade = conexao.execute("""
                SELECT COUNT(*) AS total
                FROM usuarios
                WHERE perfil = 'proprietario'
                  AND ativo = 1
            """).fetchone()["total"]

            if quantidade <= 1:
                return "Não é possível desativar o último proprietário."

        conexao.execute("""
            UPDATE usuarios
            SET ativo = 0
            WHERE id = ?
        """, (usuario_id,))

        conexao.commit()

        return "Usuário desativado com sucesso!"

    finally:
        conexao.close()


def reativar_usuario(usuario_id):
    """Reativa um usuário anteriormente desativado."""

    conexao = conectar()

    try:
        usuario = conexao.execute("""
            SELECT id, ativo
            FROM usuarios
            WHERE id = ?
        """, (usuario_id,)).fetchone()

        if usuario is None:
            return "Usuário não encontrado."

        if usuario["ativo"] == 1:
            return "Este usuário já está ativo."

        conexao.execute("""
            UPDATE usuarios
            SET ativo = 1
            WHERE id = ?
        """, (usuario_id,))

        conexao.commit()

        return "Usuário reativado com sucesso!"

    finally:
        conexao.close()


def desativar_cliente(cliente_id):
    """Desativa um cliente e seus endereços sem apagar pedidos antigos."""

    conexao = conectar()

    try:
        cliente = conexao.execute("""
            SELECT id, ativo
            FROM clientes
            WHERE id = ?
        """, (cliente_id,)).fetchone()

        if cliente is None:
            return "Cliente não encontrado."

        if cliente["ativo"] == 0:
            return "Este cliente já está inativo."

        conexao.execute("""
            UPDATE clientes
            SET ativo = 0
            WHERE id = ?
        """, (cliente_id,))

        conexao.execute("""
            UPDATE enderecos
            SET ativo = 0
            WHERE cliente_id = ?
        """, (cliente_id,))

        conexao.commit()
        return "Cliente excluído com sucesso!"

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