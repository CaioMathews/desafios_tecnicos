import React, { useState } from "react";

export function SelecaoDeChamado({ chamados }) {
  // Renderiza a lista e preserva a seleção pelo ID do chamado.

  const [idSelecionado, setIdSelecionado] = useState(null);
  let chamadoSelecionado = null;

  const itens = chamados.map((chamado) => {
    // Monta o botão de seleção de cada chamado.

    function selecionarChamado() {
      // Guarda o ID do chamado que o usuário selecionou.

      setIdSelecionado(chamado.id);
    }

    return (
      <li key={chamado.id}>
        <button type="button" onClick={selecionarChamado}>
          Chamado {chamado.id}
        </button>
      </li>
    );

  });

  for (const chamado of chamados) {

    if (chamado.id === idSelecionado) {
      chamadoSelecionado = chamado;
      break;
    }

  }

  let detalhe = null;

  if (chamadoSelecionado !== null) {

    detalhe = (
      <section aria-label="Detalhe do chamado">
        Chamado {chamadoSelecionado.id}
      </section>
    );

  }

  return (
    <>
      <ul>{itens}</ul>
      {detalhe}
    </>
  );
  
}

export function ExemploQ18() {
  // Permite ordenar a amostra e retirar o chamado 30 da lista.

  const [chamados, setChamados] = useState([{ id: 30 }, { id: 10 }, { id: 20 }]);

  function ordenarExemplo() {
    // Reordena os chamados do exemplo sem mudar seus IDs.

    setChamados(chamados.toSorted((primeiro, segundo) => {
      // Ordena os chamados pelo ID em ordem crescente.

      return primeiro.id - segundo.id;
    }));
  }

  function removerChamado30() {
    // Remove o chamado 30 para demonstrar a ausência do detalhe.

    const chamadosRestantes = chamados.filter((chamado) => {
      // Preserva os chamados com ID diferente de 30.

      return chamado.id !== 30;
    });
    setChamados(chamadosRestantes);
  }

  return (
    <>
      <p>Selecione o chamado 30, ordene a lista e depois remova esse chamado.</p>
      <button type="button" onClick={ordenarExemplo}>Ordenar</button>
      <button type="button" onClick={removerChamado30}>Remover chamado 30</button>
      <SelecaoDeChamado chamados={chamados} />
    </>
  );
}
