const API = "http://127.0.0.1:5000";

const ganho = document.getElementById("ganho");
const gasto = document.getElementById("gasto");
const categoriaSelect = document.getElementById("categoria");
const lista = document.getElementById("lista");
const totalGanhos = document.getElementById("totalGanhos");
const totalGastos = document.getElementById("totalGastos");
const lucro = document.getElementById("lucro");

function adicionarGanho() {
    if (!ganho.value) return;

    fetch(API + "/ganho", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ valor: ganho.value })
    }).then(() => {
        ganho.value = "";
        atualizar();
    });
}

function adicionarGasto() {
    if (!gasto.value || !categoriaSelect.value) return;

    fetch(API + "/gasto", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            valor: gasto.value,
            categoria: categoriaSelect.value
        })
    }).then(() => {
        gasto.value = "";
        categoriaSelect.value = "";
        atualizar();
    });
}

function atualizar() {
    const mes = document.getElementById("mes").value;
    const ano = document.getElementById("ano").value;
    const params = mes && ano ? `?mes=${mes}&ano=${ano}` : "";

    fetch(API + "/resumo" + params)
        .then(r => r.json())
        .then(d => {
            totalGanhos.innerText = d.ganhos.toFixed(2);
            totalGastos.innerText = d.gastos.toFixed(2);
            lucro.innerText = d.lucro.toFixed(2);

            lucro.style.color =
                d.lucro > 0 ? "#16a34a" :
                d.lucro < 0 ? "#dc2626" :
                "#64748b";
        });

    fetch(API + "/extrato" + params)
        .then(r => r.json())
        .then(dados => {
            lista.innerHTML = "";
            dados.forEach(i => {
                lista.innerHTML += `
                <li>
                    <span>${i.data} - ${i.tipo} ${i.categoria || ""} - R$ ${i.valor.toFixed(2)}</span>
                    <button onclick="excluir(${i.id})">X</button>
                </li>`;
            });
        });
}

function excluir(id) {
    fetch(API + "/extrato/" + id, { method: "DELETE" })
        .then(atualizar);
}

function exportarCSV() {
    window.location = API + "/exportar/csv";
}

atualizar();
