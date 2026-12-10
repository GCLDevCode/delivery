import sqlite3


def conectar():
    conexao = sqlite3.connect("delivery.db")
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_tabelas():
    conexao = conectar()
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS entregas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            endereco TEXT NOT NULL,
            pagamento TEXT NOT NULL,
            taxa REAL NOT NULL,
            observacao TEXT,
            data TEXT NOT NULL
        )
    """)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS diarias (
            data TEXT PRIMARY KEY,
            valor REAL NOT NULL
        )
    """)
    conexao.commit()
    conexao.close()