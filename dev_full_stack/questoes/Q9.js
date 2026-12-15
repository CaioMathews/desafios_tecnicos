export async function criarChamado(

  titulo,
  exibirMensagem,
  requisitar = fetch,
) {
  // Envia o título à API e informa o resultado da criação.

  try {

    const resposta = await requisitar("/chamados", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ titulo }),
    });

    if (resposta.status === 201) {
      const chamadoCriado = await resposta.json();
      exibirMensagem("Salvo");

      return chamadoCriado;
    }

    if (resposta.status === 422) {
      const corpoDaResposta = await resposta.json();
      exibirMensagem(corpoDaResposta.erro);
      
      return null;
    }

    exibirMensagem(`Falha ao salvar (HTTP ${resposta.status}).`);
  } catch {
    exibirMensagem("Não foi possível salvar o chamado.");
  }

  return null;
}

async function responderExemplo(caminho, opcoes) {
  // Simula a validação do título e a criação de um chamado.

  const dados = JSON.parse(opcoes.body);
  console.log(opcoes.method, caminho, opcoes.body);

  if (!dados.titulo) {
    return Response.json({ erro: "Título obrigatório" }, { status: 422 });
  }

  const chamado = { id: 1, titulo: dados.titulo };
  return Response.json(chamado, { status: 201 });
}

await criarChamado("", console.log, responderExemplo);

const chamadoCriado = await criarChamado("VPN", console.log, responderExemplo);
console.log(chamadoCriado);
