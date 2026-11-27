
"use strict";

const csrfToken = document.querySelector(
    'meta[name="csrf-token"]'
).content;

const table = document.getElementById("reservations-table");

const search = document.getElementById("search");

const checkinForm = document.getElementById("checkin-form");

const checkinButton = document.getElementById("checkin-button");

const checkinMessage = document.getElementById("checkin-message");

let reservations = [];

function showMessage(text, type) {

    checkinMessage.hidden = false;

    checkinMessage.className = `form-message ${type}`;

    checkinMessage.textContent = text;

}

async function requestAPI(url, options = {}) {

    const response = await fetch(url, {

        cache: "no-store",

        ...options

    });

    if (response.status === 401) {

        window.location.href = "/login";

        throw new Error("Sessão expirada.");

    }

    const data = await response.json();

    if (!response.ok) {

        throw new Error(data.erro || "Erro na requisição.");

    }

    return data;

}

function createCell(row, text) {

    const cell = document.createElement("td");

    cell.textContent = text;

    row.appendChild(cell);

    return cell;

}

function renderTable() {

    const term = search.value.toLowerCase().trim();

    const filtered = reservations.filter(item => {

        return [

            item.nome,
            item.evento,
            item.id

        ].some(value => value.toLowerCase().includes(term));

    });

    table.replaceChildren();

    document.getElementById("table-message").textContent =
        filtered.length === 0 ? "Nenhuma reserva encontrada." : "";

    filtered.forEach(item => {

        const row = document.createElement("tr");

        createCell(row, item.nome);

        createCell(row, item.evento);

        const status = createCell(row, item.status);

        status.className =
            item.status === "confirmada"
                ? "status-blue"
                : "status-green";

        const integrity = createCell(

            row,

            item.integridade ? "Válida" : "Adulterada"

        );

        integrity.className =
            item.integridade ? "status-green" : "status-red";

        const action = document.createElement("td");

        const button = document.createElement("button");

        button.textContent = "Selecionar";

        button.className = "table-action";

        button.addEventListener("click", () => {

            document.getElementById("reservation-id").value =
                item.id;

            checkinForm.scrollIntoView({
                behavior: "smooth"
            });

        });

        action.appendChild(button);

        row.appendChild(action);

        table.appendChild(row);

    });

}

async function loadReservations() {

    try {

        const data = await requestAPI("/api/admin/reservas");

        reservations = data.reservas;

        document.getElementById("total-reservas").textContent =
            reservations.length;

        document.getElementById("total-confirmadas").textContent =
            reservations.filter(
                item => item.status === "confirmada"
            ).length;

        document.getElementById("total-utilizadas").textContent =
            reservations.filter(
                item => item.status === "utilizada"
            ).length;

        renderTable();

    } catch (error) {

        document.getElementById("table-message").textContent =
            error.message;

    }

}

checkinForm.addEventListener("submit", async event => {

    event.preventDefault();

    const id = document.getElementById(
        "reservation-id"
    ).value.trim();

    if (!id) {
        return;
    }

    checkinButton.disabled = true;

    checkinButton.textContent = "Validando...";

    try {

        const data = await requestAPI(

            `/api/reservas/${encodeURIComponent(id)}/checkin`,

            {

                method: "POST",

                headers: {
                    "X-CSRF-Token": csrfToken
                }

            }

        );

        showMessage(data.mensagem, "success");

        checkinForm.reset();

        await loadReservations();

    } catch (error) {

        showMessage(error.message, "error");

    } finally {

        checkinButton.disabled = false;

        checkinButton.textContent = "Validar entrada";

    }

});

search.addEventListener("input", renderTable);

document.getElementById("refresh-button")
    .addEventListener("click", loadReservations);

loadReservations();
