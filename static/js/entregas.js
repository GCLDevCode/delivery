document.addEventListener("DOMContentLoaded", function () {

    // ========================================================
    // 1. LOCALIZAR OS FORMULÁRIOS DE PAGAMENTO
    // ========================================================

    const formularios = document.querySelectorAll(
        ".formulario-pagamento-entrega"
    );


    // ========================================================
    // 2. CONFIGURAR CADA ENTREGA
    // ========================================================

    formularios.forEach(formulario => {

        const total = Number(formulario.dataset.total);

        const formaPagamento = formulario.querySelector(".forma-entrega");

        const areaDinheiro = formulario.querySelector(".entrega-dinheiro");

        const campoValor = formulario.querySelector(
            'input[name="valor_entregue"]'
        );

        const trocoElemento = formulario.querySelector(
            ".entrega-troco strong"
        );


        // ====================================================
        // 3. MOSTRAR OU OCULTAR CAMPO DE DINHEIRO
        // ====================================================

        function atualizarFormaPagamento() {

            const dinheiroSelecionado = formaPagamento.value === "D";

            areaDinheiro.hidden = !dinheiroSelecionado;

            campoValor.required = dinheiroSelecionado;

            if (!dinheiroSelecionado) {
                campoValor.value = "";
                atualizarTroco();
            }

        }


        // ====================================================
        // 4. CALCULAR TROCO
        // ====================================================

        function atualizarTroco() {

            const valorEntregue = Number(campoValor.value) || 0;

            const diferenca = valorEntregue - total;

            if (valorEntregue === 0) {
                trocoElemento.textContent = "R$ 0,00";
                return;
            }

            if (diferenca < 0) {
                trocoElemento.textContent = "Valor insuficiente";
                trocoElemento.classList.add("troco-insuficiente");
                return;
            }

            trocoElemento.classList.remove("troco-insuficiente");

            trocoElemento.textContent = diferenca.toLocaleString("pt-BR", {
                style: "currency",
                currency: "BRL"
            });

        }


        // ====================================================
        // 5. VALIDAR VALOR ANTES DE ENVIAR
        // ====================================================

        formulario.addEventListener("submit", function (evento) {

            if (formaPagamento.value === "D") {

                const valorEntregue = Number(campoValor.value);

                if (
                    campoValor.value === "" ||
                    !Number.isFinite(valorEntregue) ||
                    valorEntregue < total
                ) {

                    evento.preventDefault();

                    alert(
                        "O valor entregue deve ser igual ou superior ao total do pedido."
                    );

                    campoValor.focus();

                }

            }

        });


        // ====================================================
        // 6. EVENTOS
        // ====================================================

        formaPagamento.addEventListener(
            "change",
            atualizarFormaPagamento
        );

        campoValor.addEventListener(
            "input",
            atualizarTroco
        );


        // ====================================================
        // 7. INICIALIZAÇÃO
        // ====================================================

        atualizarFormaPagamento();
        atualizarTroco();

    });

});