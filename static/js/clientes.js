
/* ============================================================
   SISTEMA TEMPERO CASEIRO
   Arquivo: static/js/clientes.js

   OBJETIVO:
   Controlar a pesquisa de clientes.

   FUNCIONALIDADES:
   01. Pesquisa por nome.
   02. Pesquisa por telefone.
   03. Atualização instantânea dos resultados.
   04. Contagem de clientes encontrados.
   ============================================================ */


document.addEventListener("DOMContentLoaded", function () {

    const campoPesquisa = document.getElementById("pesquisaCliente");
    const listaClientes = document.getElementById("listaClientes");
    const contador = document.getElementById("resultadoPesquisa");

    if (!campoPesquisa || !listaClientes || !contador) {
        return;
    }

    const clientes = listaClientes.querySelectorAll(".cliente-card");


    /* ========================================================
       01. NORMALIZAÇÃO DO TEXTO

       Remove acentos e converte o texto para minúsculas.
       ======================================================== */

    function normalizarTexto(valor) {
        return valor
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .toLowerCase()
            .trim();
    }


    /* ========================================================
       02. NORMALIZAÇÃO DO TELEFONE

       Mantém somente os números.
       Exemplo: (22) 99999-9999 vira 22999999999.
       ======================================================== */

    function normalizarTelefone(valor) {
        return valor.replace(/\D/g, "");
    }


    /* ========================================================
       03. EXECUÇÃO DA PESQUISA

       Pesquisa por nome ou telefone enquanto o usuário digita.
       ======================================================== */

    campoPesquisa.addEventListener("input", function () {

        const pesquisa = normalizarTexto(campoPesquisa.value);
        const pesquisaTelefone = normalizarTelefone(pesquisa);

        let encontrados = 0;

        clientes.forEach(function (cliente) {

            const nome = normalizarTexto(
                cliente.dataset.nome || ""
            );

            const telefone = normalizarTelefone(
                cliente.dataset.telefone || ""
            );

            const encontrouNome = nome.includes(pesquisa);

            const encontrouTelefone =
                pesquisaTelefone !== "" &&
                telefone.includes(pesquisaTelefone);

            const encontrou =
                pesquisa === "" ||
                encontrouNome ||
                encontrouTelefone;

            cliente.classList.toggle(
                "cliente-oculto",
                !encontrou
            );

            if (encontrou) {
                encontrados++;
            }

        });


        /* ====================================================
           04. ATUALIZAÇÃO DO CONTADOR
           ==================================================== */

        contador.textContent =
            encontrados + (
                encontrados === 1
                    ? " cliente encontrado"
                    : " clientes encontrados"
            );

    });

});