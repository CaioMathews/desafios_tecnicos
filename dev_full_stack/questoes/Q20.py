import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def enviar_requisicao(origem, metodo, caminho, dados=None):
    # Envia uma requisição HTTP e retorna o status e o corpo disponível.

    corpo = None
    cabecalhos = {}

    if dados is not None:
        corpo = json.dumps(dados).encode("utf-8")
        cabecalhos["Content-Type"] = "application/json"

    requisicao = Request(
        f"{origem.rstrip('/')}{caminho}",
        data=corpo,
        headers=cabecalhos,
        method=metodo,
    )

    try:

        with urlopen(requisicao, timeout=5) as resposta:
            return resposta.status, json.load(resposta)
        
    except HTTPError as resposta:

        with resposta:
            return resposta.code, None


def verificar_edicao_rejeitada(origem, preparar_chamado):
    # Confirma que a edição inválida preserva o título original.

    preparar_chamado(21, "Rede")

    resposta_edicao = enviar_requisicao(
        origem, "PATCH", "/chamados/21", {"titulo": " ab "}
    )

    status_edicao = resposta_edicao[0]
    assert status_edicao == 422, status_edicao

    status_leitura, chamado = enviar_requisicao(origem, "GET", "/chamados/21")
    assert status_leitura == 200, status_leitura
    assert chamado["titulo"] == "Rede", chamado


def verificar_edicao_valida(origem, preparar_chamado):
    # Confirma que o novo título é salvo e retornado em uma nova leitura.
    
    preparar_chamado(21, "Rede")

    status_edicao, chamado_salvo = enviar_requisicao(
        origem, "PATCH", "/chamados/21", {"titulo": "VPN"}
    )
    assert status_edicao == 200, status_edicao
    assert chamado_salvo["titulo"] == "VPN", chamado_salvo

    status_leitura, chamado = enviar_requisicao(origem, "GET", "/chamados/21")
    assert status_leitura == 200, status_leitura
    assert chamado["titulo"] == "VPN", chamado


def verificar_rota_inexistente(origem, preparar_chamado):
    # Confirma que os dois métodos rejeitam a rota e preservam o chamado.

    preparar_chamado(21, "Rede")
    rota_inexistente = "/rota-inexistente"

    status_get, _ = enviar_requisicao(origem, "GET", rota_inexistente)
    assert status_get == 404, f"GET na rota inexistente retornou {status_get}."

    status_patch, _ = enviar_requisicao(
        origem, "PATCH", rota_inexistente, {"titulo": "VPN"}
    )

    assert status_patch == 404, f"PATCH na rota inexistente retornou {status_patch}."

    status_leitura, chamado = enviar_requisicao(origem, "GET", "/chamados/21")
    assert status_leitura == 200, status_leitura
    assert chamado["titulo"] == "Rede", chamado


chamado_de_exemplo = {}

def preparar_chamado(id_chamado, titulo):
    # Repõe os dados iniciais antes de cada cenário.

    chamado_de_exemplo.update(id=id_chamado, titulo=titulo)

class ApiDeExemplo(BaseHTTPRequestHandler):

    def log_message(self, formato, *argumentos):
        # Deixa no terminal apenas os resultados dos testes.

        pass

    def responder_json(self, status, dados):
        # Envia o status HTTP e o corpo JSON da resposta.

        corpo = json.dumps(dados).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        # Retorna o estado atual do chamado 21.

        if self.path != "/chamados/21":
            self.responder_json(404, {"erro": "Rota não encontrada"})
            return

        self.responder_json(200, chamado_de_exemplo)

    def do_PATCH(self):
        # Valida o novo título antes de alterar o chamado.

        if self.path != "/chamados/21":
            self.responder_json(404, {"erro": "Rota não encontrada"})
            return

        tamanho = int(self.headers["Content-Length"])
        dados = json.loads(self.rfile.read(tamanho))
        titulo = dados["titulo"].strip()

        if len(titulo) < 3:
            self.responder_json(422, {"erro": "Título curto"})
            return

        chamado_de_exemplo["titulo"] = titulo
        self.responder_json(200, chamado_de_exemplo)

with HTTPServer(("127.0.0.1", 0), ApiDeExemplo) as servidor:

    origem = f"http://127.0.0.1:{servidor.server_port}"
    thread_servidor = Thread(target=servidor.serve_forever)
    thread_servidor.start()

    try:

        verificar_edicao_rejeitada(origem, preparar_chamado)
        print(f"HTTP 422. Título após a rejeição: {chamado_de_exemplo['titulo']}")

        verificar_edicao_valida(origem, preparar_chamado)
        print(f"HTTP 200. Título após a edição: {chamado_de_exemplo['titulo']}")

        verificar_rota_inexistente(origem, preparar_chamado)
        print("HTTP 404 para GET e PATCH na rota inexistente.")

    finally:

        servidor.shutdown()
        thread_servidor.join()
