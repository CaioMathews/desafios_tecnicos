import React, { useState } from "react";

export function ListaDeChamados({ chamadosIniciais }) {
  // Renderiza os chamados e oferece uma ação para concluir cada item.

  const [chamados, setChamados] = useState(chamadosIniciais);

  function concluir(idChamado) {
    // Fecha o chamado escolhido e preserva os demais itens.

    setChamados((chamadosAtuais) => {
      // Cria a nova lista com o status atualizado para o ID recebido.

      const chamadosAtualizados = [];

      for (const chamado of chamadosAtuais) {

        if (chamado.id === idChamado) {
          chamadosAtualizados.push({ ...chamado, status: "fechado" });
        } else {
          chamadosAtualizados.push(chamado);
        }

      }

      return chamadosAtualizados;
    });
  }

  const itens = chamados.map((chamado) => {
    // Monta a linha e o botão de conclusão de cada chamado.

    function concluirEsteChamado() {
      // Conclui o chamado associado ao botão clicado.

      concluir(chamado.id);
    }

    return (
      <li key={chamado.id}>
        {chamado.titulo}: {chamado.status}
        <button type="button" onClick={concluirEsteChamado}>
          Concluir {chamado.titulo}
        </button>
      </li>
    );
    
  });

  return <ul>{itens}</ul>;
}

export function ExemploQ8() {
  // Permite concluir um chamado e observar o status dos dois itens.

  const chamados = [
    { id: 1, titulo: "Rede", status: "aberto" },
    { id: 2, titulo: "VPN", status: "aberto" },
  ];

  return <ListaDeChamados chamadosIniciais={chamados} />;
}
