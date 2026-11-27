
"use strict";

/* =========================================
   BORA+ | MENU MOBILE
   ========================================= */

const menuToggle = document.getElementById("menu-toggle");
const navLinks = document.getElementById("nav-links");

function closeMenu() {

    navLinks.classList.remove("open");
    menuToggle.classList.remove("active");

    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Abrir menu");

}

menuToggle.addEventListener("click", () => {

    const isOpen = navLinks.classList.toggle("open");

    menuToggle.classList.toggle("active", isOpen);

    menuToggle.setAttribute(
        "aria-expanded",
        String(isOpen)
    );

    menuToggle.setAttribute(
        "aria-label",
        isOpen ? "Fechar menu" : "Abrir menu"
    );

});

navLinks.querySelectorAll("a").forEach(link => {

    link.addEventListener("click", closeMenu);

});

document.addEventListener("keydown", event => {

    if (event.key === "Escape") {

        const wasOpen = navLinks.classList.contains("open");

        closeMenu();

        if (wasOpen) {
            menuToggle.focus();
        }

    }

});

window.matchMedia("(min-width: 900px)")
    .addEventListener("change", closeMenu);


/* =========================================
   SCROLL REVEAL
   ========================================= */

const revealElements = document.querySelectorAll(".reveal");

const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
).matches;

if ("IntersectionObserver" in window && !reducedMotion) {

    const observer = new IntersectionObserver(

        entries => {

            entries.forEach(entry => {

                if (entry.isIntersecting) {

                    entry.target.classList.remove(
                        "reveal-pending"
                    );

                    observer.unobserve(entry.target);

                }

            });

        },

        {
            threshold: 0.12,
            rootMargin: "0px 0px -20px 0px"
        }

    );

    revealElements.forEach(element => {

        element.classList.add("reveal-pending");

        observer.observe(element);

    });

}


/* =========================================
   SELEÇÃO DE EVENTOS
   ========================================= */

const eventSelect = document.getElementById("evento");

const eventButtons = document.querySelectorAll(".event-select");

eventButtons.forEach(button => {

    button.addEventListener("click", () => {

        const selectedEvent = button.dataset.event;

        eventSelect.value = selectedEvent;

    });

});


/* =========================================
   FORMULÁRIO DE RESERVAS
   ========================================= */

const reservationForm = document.getElementById(
    "reservation-form"
);

const submitButton = document.getElementById(
    "submit-button"
);

const formMessage = document.getElementById(
    "form-message"
);

function showMessage(message, type) {

    formMessage.hidden = false;

    formMessage.className = `form-message ${type}`;

    // textContent evita interpretar dados como HTML.
    formMessage.textContent = message;

    formMessage.focus();

}

reservationForm.addEventListener("submit", async event => {

    event.preventDefault();

    const nome = document.getElementById("nome").value.trim();

    const evento = eventSelect.value.trim();

    const documento = document.getElementById(
        "documento"
    ).value.trim();

    if (!nome || !evento || !documento) {

        showMessage(
            "Preencha todos os campos obrigatórios.",
            "error"
        );

        return;

    }

    const reservationData = {
        nome: nome,
        evento: evento,
        documento: documento
    };

    submitButton.disabled = true;

    submitButton.textContent = "Processando reserva...";

    formMessage.hidden = true;

    const controller = new AbortController();

    const timeout = setTimeout(() => {
        controller.abort();
    }, 15000);

    try {

        const response = await fetch("/api/reservas", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(reservationData),

            signal: controller.signal,

            cache: "no-store"

        });

        if (response.status === 429) {

            showMessage(
                "Acesso temporariamente bloqueado. " +
                "Aguarde alguns minutos antes de tentar novamente.",
                "error"
            );

            return;

        }

        const data = await response.json();

        if (!response.ok) {

            showMessage(
                data.erro || "Não foi possível realizar a reserva.",
                "error"
            );

            return;

        }

        if (response.status !== 201 || !data.id) {

            showMessage(
                "O servidor retornou uma resposta inesperada.",
                "error"
            );

            return;

        }

        showMessage(
            "Reserva confirmada com sucesso! " +
            "Guarde seu ID para o check-in: " + data.id,
            "success"
        );

        reservationForm.reset();

    } catch (error) {

        if (error.name === "AbortError") {

            showMessage(
                "O servidor demorou para responder. " +
                "Verifique se a reserva foi criada antes de repetir.",
                "error"
            );

        } else {

            showMessage(
                "Não foi possível confirmar a resposta do servidor. " +
                "Verifique a conexão e a reserva antes de tentar novamente.",
                "error"
            );

        }

    } finally {

        clearTimeout(timeout);

        submitButton.disabled = false;

        submitButton.textContent = "Confirmar reserva";

    }

});


/* =========================================
   ANO AUTOMÁTICO DO RODAPÉ
   ========================================= */

document.getElementById("current-year").textContent =
    new Date().getFullYear();
