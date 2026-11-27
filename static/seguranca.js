
"use strict";

let loading = false;

function renderBlockedIPs(items) {

    const table = document.getElementById("blocked-table");

    table.replaceChildren();

    if (items.length === 0) {

        const row = document.createElement("tr");

        const cell = document.createElement("td");

        cell.colSpan = 2;

        cell.textContent = "Nenhum IP bloqueado.";

        row.appendChild(cell);

        table.appendChild(row);

        return;

    }

    items.forEach(item => {

        const row = document.createElement("tr");

        const ip = document.createElement("td");

        const remaining = document.createElement("td");

        ip.textContent = item.ip;

        remaining.textContent = `${item.segundos} segundos`;

        row.append(ip, remaining);

        table.appendChild(row);

    });

}

async function loadSecurity() {

    if (loading) {
        return;
    }

    loading = true;

    const status = document.getElementById("server-status");

    try {

        const response = await fetch("/api/admin/seguranca", {

            cache: "no-store"

        });

        if (response.status === 401) {

            window.location.href = "/login";

            return;

        }

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.erro || "Falha ao consultar servidor."
            );

        }

        status.textContent = "● Servidor operacional";

        status.className = "status-green";

        document.getElementById("alert-count").textContent =
            data.total_alertas;

        document.getElementById("blocked-count").textContent =
            data.ips_bloqueados.length;

        document.getElementById("valid-count").textContent =
            data.reservas_validas;

        document.getElementById("invalid-count").textContent =
            data.reservas_invalidas;

        document.getElementById("tls-status").textContent =
            data.conexao_segura ? "Conexão HTTPS" : "Não protegida";

        document.getElementById("security-logs").textContent =
            data.logs.length
                ? data.logs.join("\n")
                : "Nenhum alerta registrado.";

        renderBlockedIPs(data.ips_bloqueados);

        document.getElementById("last-update").textContent =
            "Última atualização: " +
            new Date().toLocaleTimeString("pt-BR");

    } catch (error) {

        status.textContent = error.message;

        status.className = "status-red";

    } finally {

        loading = false;

    }

}

document.getElementById("security-refresh")
    .addEventListener("click", loadSecurity);

loadSecurity();

setInterval(() => {

    if (!document.hidden) {

        loadSecurity();

    }

}, 5000);
