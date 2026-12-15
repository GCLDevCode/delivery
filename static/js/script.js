let entregas = [];

function formatar(valor) {
  return "R$ " + valor.toFixed(2).replace(".", ",");
}

function textoDaEntrega(entrega) {
  let texto = entrega.endereco + " - " + entrega.pagamento + " - " + formatar(entrega.taxa);

  if (entrega.observacao) {
    texto = texto + " - " + entrega.observacao;
  }

  return texto;
}

async function carregarEntregas() {
  const resposta = await fetch("/api/entregas");

  if (resposta.status === 401) {
    window.location.href = "/login";
    return;
  }

  entregas = await resposta.json();
  atualizarTela();
}

async function removerEntrega(id) {
  await fetch("/api/entregas/" + id, { method: "DELETE" });
  carregarEntregas();
}

function gerarRelatorio() {
  const hoje = new Date().toLocaleDateString("pt-BR");
  const diaria = Number(document.getElementById("diaria").value) || 0;
  let texto = "RELATÓRIO DE ENTREGAS - " + hoje + "\n\n";
  let totalTaxas = 0;

  for (let i = 0; i < entregas.length; i++) {
    texto = texto + (i + 1) + ") " + textoDaEntrega(entregas[i]) + "\n";
    totalTaxas = totalTaxas + entregas[i].taxa;
  }

  texto = texto + "\nTotal de taxas: " + formatar(totalTaxas);
  texto = texto + "\nDiária: " + formatar(diaria);
  texto = texto + "\nTOTAL: " + formatar(totalTaxas + diaria);

  document.getElementById("relatorio").value = texto;
}

function atualizarTela() {
  const lista = document.getElementById("lista");
  lista.innerHTML = "";
  let totalTaxas = 0;

  for (const entrega of entregas) {
    const item = document.createElement("li");
    item.textContent = textoDaEntrega(entrega);

    const botao = document.createElement("button");
    botao.textContent = "Remover";
    botao.addEventListener("click", function () {
      removerEntrega(entrega.id);
    });

    item.appendChild(botao);
    lista.appendChild(item);
    totalTaxas = totalTaxas + entrega.taxa;
  }

  const diaria = Number(document.getElementById("diaria").value) || 0;
  const total = totalTaxas + diaria;
  document.getElementById("total").textContent = "Total: " + formatar(total);

  gerarRelatorio();
}


document.getElementById("adicionar").addEventListener("click", async function () {
  const endereco = document.getElementById("endereco").value.trim();
  const pagamento = document.getElementById("pagamento").value;
  const taxaTexto = document.getElementById("taxa").value.trim();
  const observacao = document.getElementById("observacao").value.trim();

  // Verifica se os campos obrigatórios foram preenchidos
  if (endereco === "" || taxaTexto === "") {
    alert("Preencha o endereço e a taxa da entrega.");
    return;
  }

  // Converte a taxa para número
  const taxa = Number(taxaTexto);

  // Verifica se a taxa é válida
  if (!Number.isFinite(taxa) || taxa < 0) {
    alert("Informe uma taxa válida e não negativa.");
    return;
  }

  try {
    const resposta = await fetch("/api/entregas", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        endereco: endereco,
        pagamento: pagamento,
        taxa: taxa,
        observacao: observacao
      })
    });

    if (resposta.status === 401) {
      window.location.href = "/login";
      return;
    }

    if (!resposta.ok) {
      throw new Error("Erro ao cadastrar entrega.");
    }

    // Limpa os campos somente depois do cadastro confirmado
    document.getElementById("endereco").value = "";
    document.getElementById("taxa").value = "";
    document.getElementById("observacao").value = "";

    await carregarEntregas();


  } catch (erro) {
    alert("Não foi possível cadastrar a entrega. Tente novamente.");
    console.error(erro);
  }
});


async function carregarDiaria() {
  const resposta = await fetch("/api/diaria");
  const dados = await resposta.json();
  document.getElementById("diaria").value = dados.valor;
  atualizarTela();
}

document.getElementById("diaria").addEventListener("input", async function () {
  atualizarTela();
  await fetch("/api/diaria", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      valor: Number(document.getElementById("diaria").value) || 0
    })
  });
});


document.getElementById("copiar").addEventListener("click", async function () {
    const texto = document.getElementById("relatorio").value;

    try {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(texto);
        } else {
            const campo = document.getElementById("relatorio");

            campo.focus();
            campo.select();
            campo.setSelectionRange(0, campo.value.length);

            const sucesso = document.execCommand("copy");

            if (!sucesso) {
                throw new Error("Não foi possível copiar.");
            }
        }

        alert("Relatório copiado com sucesso!");
    } catch (erro) {
        alert("Não foi possível copiar automaticamente. Selecione o texto do relatório e copie manualmente.");
    }
});


carregarEntregas();
carregarDiaria();