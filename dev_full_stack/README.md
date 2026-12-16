# Desafio técnico de desenvolvimento full stack

## Informações do projeto

As 20 soluções estão em [questoes](questoes/). A seção [Soluções do desafio](#soluções-do-desafio) explica cada solução e reúne os resultados dos exemplos.

### Como executar os exemplos

Na raiz do repositório, entre na pasta `dev_full_stack` com `cd dev_full_stack` antes de executar os exemplos.

| Questões | Comando |
| --- | --- |
| 1 a 4, 10 a 14 e 20 | Use Python 3.10 ou superior. Execute, por exemplo, `python questoes/Q1.py`. A saída é `[2, 9, 7, 5]`. Troque o nome do arquivo para executar outra questão. |
| 5, 6, 15 e 16 | Veja [Como executar as consultas SQL](#como-executar-as-consultas-sql). |
| 7, 8, 17 e 18 | Veja [Como abrir os exemplos React](#como-abrir-os-exemplos-react). |
| 9 e 19 | Use uma versão recente do Node.js 24. Execute `node questoes/Q9.js` ou `node questoes/Q19.js` para ver a requisição e o resultado no terminal. |

A questão 9 simula as respostas da API. As questões 19 e 20 iniciam servidores locais de demonstração e os encerram quando terminam. A parte em Python usa apenas a biblioteca padrão.

### Como executar as consultas SQL

Com o cliente `psql` no PATH e um PostgreSQL em execução, rode o comando abaixo na pasta `dev_full_stack`. Ajuste o banco e informe o usuário de conexão com `-U` se necessário.

```bash
psql -v ON_ERROR_STOP=1 -d postgres -f questoes/Q5.sql
```

Se estiver usando o [PostgreSQL do Docker Compose](../engenharia_de_dados/README.md#como-subir-o-ambiente), use o `psql` do contêiner. No Git Bash, rode:

```bash
docker compose -f ../engenharia_de_dados/compose.yaml exec -T postgres psql -U taxi -d taxi -v ON_ERROR_STOP=1 < questoes/Q5.sql
```

No PowerShell, rode:

```powershell
Get-Content -Raw questoes/Q5.sql | docker compose -f ../engenharia_de_dados/compose.yaml exec -T postgres psql -U taxi -d taxi -v ON_ERROR_STOP=1
```

Troque `Q5.sql` por `Q6.sql`, `Q15.sql` ou `Q16.sql` para rodar os outros exemplos. Eles usam tabelas temporárias.

### Como abrir os exemplos React

Em uma aplicação React com suporte a JSX, copie a pasta `questoes/` para dentro de `src/` e use este exemplo em `src/App.jsx`.

```jsx
import { ExemploQ7 } from "./questoes/Q7.jsx";

export default function App() {
  return <ExemploQ7 />;
}
```

Use `ExemploQ8`, `ExemploQ17` ou `ExemploQ18` e o arquivo correspondente para abrir os outros exemplos.

## Soluções do desafio

### 1. Fila de prioridades

[Solução — Q1.py](questoes/Q1.py)

```python
def ordenar_protocolos(protocolos_com_prioridade):
    # Agrupa os protocolos por prioridade e mantém a primeira ocorrência.

    protocolos_registrados = set()
    protocolos_alta_prioridade = []
    outros_protocolos = []

    for protocolo, prioridade in protocolos_com_prioridade:

        if protocolo in protocolos_registrados:
            continue

        protocolos_registrados.add(protocolo)

        if prioridade == "alta":
            protocolos_alta_prioridade.append(protocolo)
        else:
            outros_protocolos.append(protocolo)

    return protocolos_alta_prioridade + outros_protocolos
```

**Linguagem escolhida para as questões de programação:** Python.

**Saída:** `[2, 9, 7, 5]`. O protocolo 7 permanece no grupo normal porque essa foi sua primeira ocorrência.

![Saída da questão 1 com os protocolos na ordem 2, 9, 7 e 5](prints/Q1.png)

### 2. Tempo em atendimento

[Solução — Q2.py](questoes/Q2.py)

```python
def tempo_em_atendimento(eventos, minuto_atual):
    # Soma os períodos ativos do chamado até o minuto atual.

    total_minutos = 0
    minuto_inicio = None

    for tipo_evento, minuto_evento in eventos:

        if tipo_evento == "início":
            minuto_inicio = minuto_evento
        else:
            total_minutos += minuto_evento - minuto_inicio
            minuto_inicio = None

    if minuto_inicio is not None:
        total_minutos += minuto_atual - minuto_inicio

    return total_minutos
```

A função recebe pares `(tipo, minuto)`, com os tipos `"início"` e `"pausa"` alternados conforme o enunciado.

**Exemplo:** `(12 - 5) + (29.7 - 20) = 16.7` minutos. Para uma lista vazia, o retorno é `0`.

![Saída da questão 2 com 16,7 minutos de atendimento e zero para a lista vazia](prints/Q2.png)

### 3. Encaminhamento de chamados

[Solução — Q3.py](questoes/Q3.py)

```python
def encaminhar(bloqueado, critico, horas_em_aberto):
    # Define o destino do chamado conforme bloqueio, urgência e prazo.

    if bloqueado == "sim":
        return "triagem"

    if critico == "sim" or horas_em_aberto >= 48:
        return "plantão"

    return "fila"
```

| Bloqueado | Crítico | Horas | Resultado |
| --- | --- | ---: | --- |
| Sim | Sim | 60 | `"triagem"` |
| Não | Não | 48 | `"plantão"` |
| Não | Não | 47 | `"fila"` |

O primeiro caso detecta a inversão das regras. Se a urgência fosse avaliada primeiro, o chamado iria para o plantão apesar do bloqueio.

![Saída da questão 3 com os resultados triagem, plantão e fila](prints/Q3.png)

### 4. Lote de importação

[Solução — Q4.py](questoes/Q4.py)

```python
import re
from decimal import Decimal

def importar_lote(linhas):
    # Separa os protocolos válidos dos números das linhas rejeitadas.

    protocolos_validos = []
    linhas_rejeitadas = []

    for numero_linha, linha in enumerate(linhas, start=1):

        campos = linha.split(";")

        if len(campos) != 2:
            linhas_rejeitadas.append(numero_linha)
            continue

        texto_protocolo, titulo = campos
        protocolo_so_tem_digitos = re.fullmatch(r"[0-9]+", texto_protocolo)
        titulo_tem_tamanho_minimo = len(titulo.strip()) >= 3

        if not protocolo_so_tem_digitos or not titulo_tem_tamanho_minimo:
            linhas_rejeitadas.append(numero_linha)
            continue

        protocolo = int(Decimal(texto_protocolo))

        if protocolo == 0:
            linhas_rejeitadas.append(numero_linha)
            continue

        protocolos_validos.append(protocolo)

    return protocolos_validos, linhas_rejeitadas
```

O formato `protocolo;título` é interpretado como dois campos com um único separador.

**Saída:** `([12, 18], [2, 3, 5])`. A linha 2 tem protocolo inválido, a linha 3 tem título curto e a linha 5 não tem separador.

![Saída da questão 4 com os protocolos válidos 12 e 18 e as linhas rejeitadas 2, 3 e 5](prints/Q4.png)

### 5. Três chamados para revisão

[Solução — Q5.sql](questoes/Q5.sql)

```sql
SELECT
    id,
    abertura
FROM chamados
WHERE status = 'aberto'
    AND prioridade = 'alta'
ORDER BY
    abertura ASC,
    id ASC
LIMIT 3;
```

**IDs em ordem:** `[3, 8, 5]`.

### 6. Equipes com fila vazia

[Solução — Q6.sql](questoes/Q6.sql)

```sql
SELECT
    equipes.id,
    COUNT(chamados.equipe_id) AS total
FROM equipes
LEFT JOIN chamados
    ON chamados.equipe_id = equipes.id
    AND chamados.status = 'aberto'
GROUP BY equipes.id
ORDER BY equipes.id;
```

O objetivo é listar todas as equipes e contar quantos chamados abertos cada uma tem. A condição `chamados.status = 'aberto'` fica no `ON`, então só chamados abertos fazem parte da junção. Quando a equipe fica sem correspondência, o `LEFT JOIN` mantém a equipe e preenche as colunas de `chamados` com `NULL`. Como `COUNT(chamados.equipe_id)` ignora `NULL`, essa equipe aparece com total zero.

| Equipe | Chamados no exemplo | Total de abertos |
| --- | --- | ---: |
| 1 | Dois abertos e um fechado | 2 |
| 2 | Um fechado | 0 |
| 3 | Nenhum chamado | 0 |

Se a condição ficasse no `WHERE`, ela seria aplicada depois do `LEFT JOIN`. A linha da equipe 2 seria descartada porque o chamado está fechado. A linha da equipe 3 também seria descartada porque seu `chamados.status` seria `NULL`, e o `WHERE` só mantém as linhas em que a condição é verdadeira.

### 7. Filtro combinado em React

[Solução — Q7.jsx](questoes/Q7.jsx)

```jsx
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
```

**IDs exibidos:** `[1, 3]`. Tanto `"Rede"` quanto `"Impressora"` contêm `"re"` após a conversão para minúsculas. O ID 2 é excluído pelo status.

### 8. Atualização de um único chamado

[Solução — Q8.jsx](questoes/Q8.jsx)

```jsx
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
```

O código altera diretamente o objeto no estado e passa o mesmo array para o setter. Como a referência do array é a mesma, o React pode pular a renderização. A atualização funcional recebe o estado mais recente, cria um novo array e copia somente o objeto correspondente ao ID.

### 9. Criação via API

[Solução — Q9.js](questoes/Q9.js)

```javascript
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
```

A requisição envia `title`, mas a API espera `titulo`. Por isso, a API responde com 422 e a mensagem `"Título obrigatório"`. O `fetch` resolve a Promise mesmo quando recebe 422. A mensagem de sucesso deve depender do HTTP 201.

No exemplo executável, o HTTP 422 exibe `"Título obrigatório"`. Com o título `"VPN"`, o HTTP 201 exibe `"Salvo"` e retorna o chamado criado.

### 10. Casos de teste para reabertura

[Solução — Q10.py](questoes/Q10.py)

| Status | Dias inteiros desde o encerramento | Resultado esperado | Defeito detectado |
| --- | ---: | --- | --- |
| Fechado | 7 | Pode reabrir | Aceitar apenas dias menores que 7 |
| Aberto | 3 | Reabertura negada | Ignorar o status |
| Fechado | 8 | Reabertura negada | Ignorar o prazo |

![Saída da questão 10 com um caso de reabertura permitido e dois negados](prints/Q10.png)

### 11. Resumo por responsável

[Solução — Q11.py](questoes/Q11.py)

```python
def responsavel_com_maior_total(lancamentos):
    # Seleciona o responsável com mais minutos de atendimento.

    total_por_responsavel = {}

    for nome, minutos in lancamentos:

        if minutos <= 0:
            continue

        nome_normalizado = nome.strip().casefold()
        total_anterior = total_por_responsavel.get(nome_normalizado, 0)
        total_por_responsavel[nome_normalizado] = total_anterior + minutos

    responsavel_escolhido = None
    maior_total = 0

    for nome in sorted(total_por_responsavel):

        total = total_por_responsavel[nome]

        if total > maior_total:
            responsavel_escolhido = nome
            maior_total = total

    return responsavel_escolhido
```

**Saída:** `"ana"`. Ana e Bia somam 15 minutos cada, e `"ana"` vem primeiro na ordem alfabética. Se todos os lançamentos forem descartados, a função retorna `None`.

![Saída da questão 11 com o nome normalizado ana](prints/Q11.png)

### 12. Duração média

[Solução — Q12.py](questoes/Q12.py)

```python
def duracao_media(duracoes):
    # Calcula a média das durações dos chamados concluídos.

    total_minutos = 0
    quantidade_concluida = 0

    for duracao in duracoes:

        if duracao is None:
            continue

        total_minutos += duracao
        quantidade_concluida += 1

    if quantidade_concluida == 0:
        return None

    return total_minutos / quantidade_concluida
```

O algoritmo divide a soma pelo tamanho da lista inteira, incluindo os chamados sem duração. O divisor correto é a quantidade de durações presentes. O valor `0` entra tanto na soma quanto na contagem.

**Exemplo:** `(10 + 5) / 2 = 7.5` minutos para `[10, None, 5]`. Sem durações presentes, o retorno é `None`.

![Saída da questão 12 com a média de 7,5 minutos](prints/Q12.png)

### 13. Reconciliação de protocolos

[Solução — Q13.py](questoes/Q13.py)

```python
def reconciliar_protocolos(servidor, aplicativo):
    # Retorna os protocolos exclusivos de cada lista em ordem crescente.

    ids_servidor = set(servidor)
    ids_aplicativo = set(aplicativo)

    somente_servidor = sorted(ids_servidor - ids_aplicativo)
    somente_aplicativo = sorted(ids_aplicativo - ids_servidor)

    return somente_servidor, somente_aplicativo
```

**Saída:** `([8, 10], [7])`. Os IDs 8 e 10 aparecem só no servidor, e o ID 7 só no aplicativo.

![Saída da questão 13 com 8 e 10 só no servidor e 7 só no aplicativo](prints/Q13.png)

### 14. Estado atual por protocolo

[Solução — Q14.py](questoes/Q14.py)

```python
def status_por_protocolo(eventos):
    # Retorna o status do evento mais recente de cada protocolo.

    ultimos_eventos = {}

    for protocolo, minuto, status in eventos:

        ultimo_evento = ultimos_eventos.get(protocolo)

        if ultimo_evento is not None:
            ultimo_minuto = ultimo_evento["minuto"]

            if minuto < ultimo_minuto:
                continue

        ultimos_eventos[protocolo] = {"minuto": minuto, "status": status}

    status_atual = {}

    for protocolo, ultimo_evento in ultimos_eventos.items():
        status_atual[protocolo] = ultimo_evento["status"]

    return status_atual
```

**Saída:** `{3: "fechado", 5: "fechado"}`. Para o protocolo 3, vale o minuto 15. Para o 5, vale o último evento recebido no minuto 8.

![Saída da questão 14 com os protocolos 3 e 5 fechados](prints/Q14.png)

### 15. Filtro após a soma

[Solução — Q15.sql](questoes/Q15.sql)

```sql
SELECT
    protocolo,
    SUM(minutos) AS total
FROM apontamentos
GROUP BY protocolo
HAVING SUM(minutos) >= 60
ORDER BY
    total DESC,
    protocolo ASC;
```

| Protocolo | Total |
| ---: | ---: |
| 8 | 80 |
| 7 | 60 |

Filtrar com `WHERE minutos >= 60` descartaria os apontamentos de 35 e 25 minutos do protocolo 7, que juntos atingem o limite. Também descartaria os 20 minutos do protocolo 8, reduzindo seu total para 60.

### 16. Chamados sem comentário

[Solução — Q16.sql](questoes/Q16.sql)

```sql
SELECT chamados.id
FROM chamados
WHERE chamados.status = 'aberto'
    AND NOT EXISTS (
        SELECT 1
        FROM comentarios
        WHERE comentarios.chamado_id = chamados.id
    );
```

Para o chamado 5, `NOT IN (4, NULL)` resulta em valor desconhecido, porque a comparação com `NULL` é desconhecida. O `WHERE` mantém apenas condições verdadeiras. Com `NOT EXISTS`, o comentário com ID nulo não satisfaz a igualdade com nenhum chamado.

**Saída:** `[5]`.

### 17. Formulário que apaga o título

[Solução — Q17.jsx](questoes/Q17.jsx)

```jsx
const [titulo, setTitulo] = useState("");
const [enviando, setEnviando] = useState(false);
const [mensagemDeErro, setMensagemDeErro] = useState("");
const envioEmCurso = useRef(false);

async function enviar(evento) {
  // Salva o título, bloqueia envios simultâneos e trata falhas.

  evento.preventDefault();

  if (envioEmCurso.current) {
    return;
  }

  envioEmCurso.current = true;
  setEnviando(true);
  setMensagemDeErro("");

  try {

    await salvar(titulo);
    setTitulo("");

  } catch (falha) {

    let mensagem = falha?.message;

    if (typeof falha === "string") {
      mensagem = falha;
    }

    setMensagemDeErro(mensagem || "Não foi possível salvar o chamado.");

  } finally {

    envioEmCurso.current = false;
    setEnviando(false);

  }
}

let alerta = null;

if (mensagemDeErro) {
  alerta = <p role="alert">{mensagemDeErro}</p>;
}
```

```jsx
<button type="submit" disabled={enviando}>
  Salvar
</button>

{alerta}
```

O formulário aguarda a confirmação do salvamento antes de limpar o título. Se houver falha, mantém o texto e exibe a mensagem de erro. A propriedade `disabled` do botão acompanha o estado `enviando`, que volta a falso quando a operação termina.

### 18. Seleção após reordenar

[Solução — Q18.jsx](questoes/Q18.jsx)

```jsx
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
```

Com o índice 0, o detalhe atual exibe o ID **30** antes da ordenação e o ID **10** depois. Ao guardar o ID 30, o detalhe continua exibindo o mesmo chamado após reordenar. Se o item sair da lista, o detalhe é ocultado. A seleção volta a aparecer se o ID retornar à lista.

### 19. Filtro que falha entre tela e API

[Solução — Q19.js](questoes/Q19.js)

A tela monta a URL com `situacao`, enquanto a API espera `status`. A correção mínima é fazer a tela enviar `GET /chamados?status=aberto` quando a opção estiver marcada.

```javascript
const url = new URL("/chamados", origem);

if (somenteAbertos) {
  url.searchParams.set("status", "aberto");
}

const resposta = await fetch(url);
```

**Teste de integração**

1. Prepare a API de teste com o chamado 1 aberto e o chamado 2 fechado.
2. Abra a tela apontada para essa API e marque “somente abertos”. Deixe a tela montar e enviar a requisição real.
3. Verifique que o GET emitido contém `status=aberto`, que a API responde com 200 e que a tela exibe somente o chamado 1.

Com o código defeituoso, a chave recebida é `situacao` e ambos os chamados aparecem.

O exemplo executável chama `buscarChamados` contra um servidor HTTP local e verifica a URL recebida e os chamados retornados.

### 20. Edição rejeitada pelo servidor

[Solução — Q20.py](questoes/Q20.py)

```python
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
```

Cada cenário começa com o chamado 21 e o título “Rede”. As funções recebem o endereço da API e uma forma de preparar esse registro. Em seguida, enviam um PATCH e consultam o chamado novamente com GET para verificar o título persistido.

O caso inválido confirma que `" ab "` tem apenas dois caracteres após retirar os espaços, resulta em 422 e mantém `"Rede"` em uma nova leitura. O controle usa `"VPN"`, confirma o HTTP 200 com o título salvo e prova que a alteração persiste no GET.

![Saída da questão 20 com HTTP 422 preservando Rede e HTTP 200 salvando VPN](prints/Q20.png)
