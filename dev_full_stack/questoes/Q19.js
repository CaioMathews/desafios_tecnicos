import assert from "node:assert/strict";
import { once } from "node:events";
import { createServer } from "node:http";

export async function buscarChamados(somenteAbertos, origem) {
  // Consulta os chamados e acrescenta o filtro quando solicitado.

  const url = new URL("/chamados", origem);

  if (somenteAbertos) {
    url.searchParams.set("status", "aberto");
  }

  const resposta = await fetch(url);
  
  if (!resposta.ok) {
    throw new Error(`Falha ao buscar chamados (HTTP ${resposta.status}).`);
  }

  return resposta.json();
}

let caminhoRecebido;

const servidor = createServer((requisicao, resposta) => {
  // Retorna a amostra do enunciado conforme o parâmetro recebido.

  caminhoRecebido = requisicao.url;
  const url = new URL(caminhoRecebido, "http://127.0.0.1");
  const chamados = [{ id: 1, status: "aberto" }];

  if (url.searchParams.get("status") !== "aberto") {
    chamados.push({ id: 2, status: "fechado" });
  }

  console.log(requisicao.method, requisicao.url);
  resposta.writeHead(200, { "Content-Type": "application/json" });
  resposta.end(JSON.stringify(chamados));
});

servidor.listen(0, "127.0.0.1");
await once(servidor, "listening");

try {

  const origem = `http://127.0.0.1:${servidor.address().port}`;
  const chamadosAbertos = await buscarChamados(true, origem);

  assert.equal(caminhoRecebido, "/chamados?status=aberto");
  assert.deepEqual(chamadosAbertos, [{ id: 1, status: "aberto" }]);

  console.log(chamadosAbertos);
} finally {

  const encerramento = once(servidor, "close");
  servidor.close();
  await encerramento;
}
