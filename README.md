# Delivery

Sistema de gestão de entregas para uma pensão, criado por um motoboy que está aprendendo a programar.

## O problema

Na pensão onde trabalho, os pedidos chegam pelo WhatsApp e o atendimento é todo manual: o atendente anota o endereço e o valor na tampa da marmita, e no fim do dia eu monto o relatório de entregas no celular, somo as taxas e a diária e envio para confirmação. Esse processo é lento e sujeito a erro de conta.

## O que o sistema faz hoje (versão 1)

- Registro de entregas com endereço, forma de pagamento, taxa e observação (troco devido, crédito do cliente etc.)
- Remoção de entregas lançadas por engano
- Soma automática das taxas e da diária
- Relatório do dia gerado automaticamente, pronto para copiar e enviar pelo WhatsApp
- Dados guardados no navegador, sem perder ao atualizar a página
- Botão para iniciar um novo dia

## Tecnologias

Python (Flask), HTML, CSS e JavaScript

## Como usar

```
python -m venv venv
venv\Scripts\Activate.ps1
pip install flask
python app.py
```

Depois abra http://127.0.0.1:5000 no navegador.

## Próximos passos

- Back-end em Python (Flask) com banco de dados SQLite
- Cadastro de clientes e cardápio
- Registro de pedidos com status (recebido, em preparo, saiu para entrega, entregue)
- Tela do motoboy com geração automática do relatório
- Integração com mensagens de WhatsApp

## Sobre mim

Sou motoboy e estou aprendendo programação construindo uma solução para o meu próprio trabalho. Meu objetivo é migrar para a área de tecnologia.

Guilherme Cerqueira Limoeiro - https://github.com/GCLDevCode