# Delivery — Tempero Caseiro

Sistema de gestão de pedidos e entregas desenvolvido para uma pensão, com foco na organização dos pedidos, controle financeiro e comunicação entre atendentes, motoboys e proprietário.

Projeto desenvolvido por um motoboy que está aprendendo programação e construindo uma solução para um problema real do seu trabalho.

## O problema

Na pensão onde trabalho, os pedidos chegam pelo WhatsApp e o atendimento é realizado manualmente.

O atendente anota o endereço e o valor na embalagem da marmita. Depois, o motoboy organiza as entregas, registra as taxas e realiza os cálculos para montar o relatório do dia.

Esse processo é lento, sujeito a erros e dificulta o controle financeiro.

O objetivo deste projeto é digitalizar esse processo e centralizar as informações em um único sistema.

## Funcionalidades

### Versão original
- Registro de entregas.
- Controle de taxas e diária.
- Cálculo automático dos valores.
- Relatório diário para envio pelo WhatsApp.
- Armazenamento de dados no navegador.

### Nova versão — Em desenvolvimento

**Autenticação e usuários**
- Sistema de login.
- Senhas protegidas por hash.
- Três perfis de acesso: proprietário, atendente e motoboy.
- Controle de permissões conforme o perfil.

**Gerenciamento de clientes**
- Cadastro de clientes.
- Telefone opcional.
- Cadastro de múltiplos endereços por cliente.
- Apelido, complemento e ponto de referência.
- Listagem de clientes e endereços.
- Edição de clientes.
- Edição e inclusão de endereços.
- Contagem de pedidos por cliente.

**Próximas funcionalidades**
- Cadastro e gerenciamento de pedidos.
- Controle de pagamentos.
- Painel de entregas para o motoboy.
- Controle financeiro e fechamento diário.
- Gerenciamento de usuários.
- Funcionamento offline e sincronização entre dispositivos.

## Tecnologias

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Git e GitHub

## Estrutura atual do projeto

```text
Tempero Caseiro/
│
├── app.py
├── app_novo.py
├── database.py
├── database_novo.py
├── criar_usuario.py
│
├── templates/
│   ├── login_novo.html
│   ├── index_novo.html
│   ├── clientes_novo.html
│   ├── clientes_lista.html
│   ├── cliente_editar.html
│   ├── endereco_novo.html
│   └── endereco_editar.html
│
├── static/
│   ├── css/
│   └── js/
│
└── README.md
```

A nova versão está sendo desenvolvida separadamente da versão original para permitir testes sem comprometer o sistema que já funciona.

## Como executar a nova versão

Clone o repositório:

```bash
git clone https://github.com/GCLDevCode/delivery.git
cd delivery
```

Crie e ative o ambiente virtual:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

Instale o Flask:

```powershell
pip install flask
```

Configure a chave de sessão:

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

Execute a nova versão:

```powershell
python app_novo.py
```

Acesse no navegador:

http://127.0.0.1:5001

**Observação:** a nova versão ainda está em desenvolvimento e utiliza um banco de dados de testes separado do sistema original.

## Objetivos do projeto

- Digitalizar o fluxo de pedidos e entregas.
- Reduzir erros nos cálculos.
- Facilitar o trabalho dos atendentes.
- Organizar as entregas dos motoboys.
- Melhorar o controle financeiro.
- Permitir utilização em dispositivos móveis.
- Implementar funcionamento offline com sincronização posterior.

## Sobre mim

Sou motoboy e estou aprendendo programação desenvolvendo uma solução para um problema que vivencio diariamente no meu trabalho.

Acredito que aprender programação construindo projetos reais é uma ótima maneira de desenvolver experiência e evoluir profissionalmente.

Meu objetivo é migrar para a área de tecnologia e me tornar desenvolvedor.

**Guilherme Cerqueira Limoeiro**

GitHub: https://github.com/GCLDevCode