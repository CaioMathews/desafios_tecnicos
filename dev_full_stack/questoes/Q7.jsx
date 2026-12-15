import React from "react";

export function ListaFiltrada({ chamados, busca, somenteAbertos }) {
  // Renderiza os chamados que correspondem à busca e ao filtro de status.

  const termoBuscado = busca.trim().toLowerCase();
  const itensVisiveis = [];

  for (const chamado of chamados) {

    if (somenteAbertos && chamado.status !== "aberto") {
      continue;
    }

    const tituloNormalizado = chamado.titulo.toLowerCase();

    if (tituloNormalizado.includes(termoBuscado)) {

      itensVisiveis.push(
        <li key={chamado.id} data-chamado-id={chamado.id}>
          {chamado.id}: {chamado.titulo}
        </li>,
      );
      
    }
  }

  return <ul>{itensVisiveis}</ul>;
}

export function ExemploQ7() {
  // Mostra o resultado da busca do enunciado entre os chamados abertos.

  const chamados = [
    { id: 1, titulo: "Rede", status: "aberto" },
    { id: 2, titulo: "Rede", status: "fechado" },
    { id: 3, titulo: "Impressora", status: "aberto" },
  ];

  return <ListaFiltrada chamados={chamados} busca=" RE " somenteAbertos />;
}
