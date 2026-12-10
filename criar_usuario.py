import sqlite3
from getpass import getpass

from werkzeug.security import generate_password_hash

from database import conectar, criar_tabelas

criar_tabelas()

usuario = input("Nome de usuário: ").strip()
senha = getpass("Senha: ")
confirmacao = getpass("Repita a senha: ")

if usuario == "" or senha == "":
    print("Usuário e senha não podem ficar vazios.")
elif senha != confirmacao:
    print("As senhas não conferem.")
else:
    conexao = conectar()
    try:
        conexao.execute(
            "INSERT INTO usuarios (usuario, senha_hash) VALUES (?, ?)",
            (usuario, generate_password_hash(senha)),
        )
        conexao.commit()
        print("Usuário criado com sucesso!")
    except sqlite3.IntegrityError:
        print("Esse nome de usuário já existe.")
    finally:
        conexao.close()