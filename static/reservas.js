
"use strict";

const form = document.getElementById("booking-form");

const eventField = document.getElementById("evento");

const button = document.getElementById("booking-button");

const message = document.getElementById("booking-message");

const pass = document.getElementById("digital-pass");

let reservationId = "";

document.querySelectorAll(".choose-event").forEach(item => {

    item.addEventListener("click", () => {

        eventField.value = item.dataset.event;

        document.getElementById("nova-reserva")
            .scrollIntoView({ behavior: "smooth" });

    });

});

function showMessage(text, type) {

    message.hidden = false;

    message.className = `form-message ${type}`;

    message.textContent = text;

}

form.addEventListener("submit", async event => {

    event.preventDefault();

    const data = {

        nome: document.getElementById("nome").value.trim(),

        evento: eventField.value.trim(),

        documento: document.getElementById("documento").value.trim()

    };

    if (!data.nome || !data.evento || !data.documento) {

        showMessage("Preencha todos os campos.", "error");

        return;

    }

    button.disabled = true;

    button.textContent = "Confirmando...";

    message.hidden = true;

    pass.hidden = true;

    reservationId = "";

    try {

        const response = await fetch("/api/reservas", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(data),

            cache: "no-store"

        });

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.erro || "Não foi possível reservar."
            );

        }

        if (response.status !== 201 || !result.id) {

            throw new Error("Resposta inesperada do servidor.");

        }

        reservationId = result.id;

        document.getElementById("pass-name").textContent =
            result.nome;

        document.getElementById("pass-event").textContent =
            result.evento;

        document.getElementById("pass-id").textContent =
            result.id;

        document.getElementById("copy-status").textContent = "";

        pass.hidden = false;

        form.reset();

        pass.scrollIntoView({ behavior: "smooth" });

    } catch (error) {

        showMessage(
            error.message +
            " Se houve falha de conexão, verifique a reserva antes de repetir.",
            "error"
        );

    } finally {

        button.disabled = false;

        button.textContent = "Confirmar reserva";

    }

});

document.getElementById("copy-reservation")
    .addEventListener("click", async () => {

        const status = document.getElementById("copy-status");

        try {

            await navigator.clipboard.writeText(reservationId);

            status.textContent = "ID copiado!";

        } catch {

            status.textContent =
                "Selecione e copie o ID manualmente.";

        }

    });
