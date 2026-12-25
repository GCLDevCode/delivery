
document.addEventListener("DOMContentLoaded", function () {

    // ========================================================
    // 1. ELEMENTOS DA TELA
    // ========================================================

    const pesquisa = document.getElementById("pesquisaPedido");
    const filtroStatus = document.getElementById("filtroStatus");
    const filtroData = document.getElementById("filtroData");

    const listaPedidos = document.getElementById("listaPedidos");
    const contador = document.getElementById("contadorPedidos");
    const mensagemVazia = document.getElementById("pedidosSemResultado");

    // Verifica se os elementos necessários existem.
    if (
        !pesquisa ||
        !filtroStatus ||
        !filtroData ||
        !listaPedidos
    ) {
        return;
    }

    const pedidos = listaPedidos.querySelectorAll(".pedido");


    // ========================================================
    // 2. NORMALIZAR TEXTO
    // Remove acentos e ignora maiúsculas e minúsculas.
    // ========================================================

    function normalizarTexto(texto) {

        return texto
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .toLowerCase()
            .trim();

    }


    // ========================================================
    // 3. FILTRAR PEDIDOS
    // Combina nome, situação e data.
    // ========================================================

    function filtrarPedidos() {

        const nomePesquisado = normalizarTexto(pesquisa.value);
        const statusSelecionado = filtroStatus.value;
        const dataSelecionada = filtroData.value;

        let quantidadeEncontrada = 0;

        pedidos.forEach(pedido => {

            const nomeCliente = normalizarTexto(pedido.dataset.nome);
            const statusPedido = pedido.dataset.status;
            const dataPedido = pedido.dataset.data;

            // Verifica o nome do cliente.
            const nomeCorresponde =
                nomeCliente.includes(nomePesquisado);

            // Verifica a situação do pagamento.
            const statusCorresponde =
                statusSelecionado === "todos" ||
                statusPedido === statusSelecionado;

            // Verifica a data do pedido.
            const dataCorresponde =
                !dataSelecionada ||
                dataPedido === dataSelecionada;

            // Todos os critérios precisam corresponder.
            const mostrar =
                nomeCorresponde &&
                statusCorresponde &&
                dataCorresponde;

            pedido.hidden = !mostrar;

            if (mostrar) {
                quantidadeEncontrada++;
            }

        });


        // ====================================================
        // 4. ATUALIZAR CONTADOR E MENSAGEM
        // ====================================================

        contador.textContent =
            quantidadeEncontrada +
            (quantidadeEncontrada === 1
                ? " pedido encontrado"
                : " pedidos encontrados");

        mensagemVazia.hidden = quantidadeEncontrada !== 0;

    }


    // ========================================================
    // 5. EVENTOS
    // ========================================================

    pesquisa.addEventListener("input", filtrarPedidos);

    filtroStatus.addEventListener("change", filtrarPedidos);

    filtroData.addEventListener("change", filtrarPedidos);


    // ========================================================
    // 6. INICIALIZAÇÃO
    // ========================================================

    filtrarPedidos();

});