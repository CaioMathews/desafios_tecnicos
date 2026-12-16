# Desafio de engenharia de dados

O desafio da Urban Mobility Analytics é transformar os registros públicos de corridas de táxi de Nova York em indicadores diários. A base obrigatória é a de janeiro de 2025. A execução completa também processa fevereiro de 2025 para demonstrar o reaproveitamento de arquivos entre execuções. [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page#2025)

O fluxo segue a arquitetura medalhão **Bronze → Silver → Gold**. A Bronze guarda os Parquets originais. A Silver trata os dados e carrega as corridas no PostgreSQL. A Gold publica os indicadores diários em uma view.

## Por que escolhi essas ferramentas

| Ferramenta | Motivo da escolha |
| --- | --- |
| Python | Tem amplo suporte da comunidade e um ecossistema de bibliotecas e ferramentas para trabalhar com dados, como PySpark, PyArrow e psycopg. A biblioteca padrão também permite baixar e conferir o Parquet em blocos com a mesma função para cada mês. |
| PySpark | Permite aplicar as regras a milhões de linhas usando operações de DataFrame. O Spark roda localmente no contêiner e escreve o resultado em Parquet. |
| Notebook | Mostra amostras, contagens e verificações da Silver ao longo do tratamento. A DAG usa as mesmas funções Python demonstradas no notebook. |
| PostgreSQL | Armazena as corridas e a referência de pagamentos em tabelas, onde posso cruzar os dados e calcular os indicadores com SQL. |
| PyArrow e psycopg | O PyArrow lê os Parquets em lotes para limitar o uso de memória. O psycopg envia os lotes ao PostgreSQL com `COPY` e mantém a carga dos dois meses dentro de uma transação. |
| Docker Compose | Reúne o banco e o Airflow com suas dependências para reproduzir o ambiente com os mesmos comandos. Os volumes preservam os dados e o histórico de execuções. |
| Airflow | Executa as tarefas na ordem certa, mantém os logs de cada uma e só inicia a Gold após a carga da Silver terminar com sucesso. |
| dbt | Mantém a consulta dos indicadores em um modelo SQL versionado e cria a view Gold no PostgreSQL a partir das duas tabelas da Silver. |

O `requirements.txt` reúne as dependências Python do Airflow e do notebook. O Dockerfile instala o dbt em um ambiente virtual dentro do mesmo contêiner, pois ele e o Airflow usam versões diferentes de `protobuf`.

## Como subir o ambiente

Com o Docker Desktop aberto, execute os comandos abaixo a partir da raiz do repositório.

```powershell
cd engenharia_de_dados
docker compose up -d --build
docker compose ps
```

No Linux, prepare a pasta de dados com o seu usuário antes de subir o ambiente. Rode os comandos abaixo na raiz do repositório. [Configuração do usuário do Airflow no Docker](https://airflow.apache.org/docs/apache-airflow/3.1.8/howto/docker-compose/)

```bash
cd engenharia_de_dados
mkdir -p data/bronze data/silver
export AIRFLOW_UID="$(id -u)"
docker compose up -d --build
docker compose ps
```

Abra o Airflow em [localhost:8080](http://localhost:8080). O usuário é `admin`. Na primeira inicialização, localize a senha gerada nos logs com `docker compose logs airflow`. Para recuperar a senha depois, use `docker compose exec airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated`.

O PostgreSQL aceita conexões locais em `127.0.0.1:15432`. O banco e o usuário são `taxi`, com senha de desenvolvimento `taxi_local`. Dentro do Compose, o Airflow se conecta ao serviço `postgres` na porta `5432` pelas variáveis `PG*`.

| Variável opcional | Valor padrão | Uso |
| --- | --- | --- |
| `AIRFLOW_PORT` | `8080` | Porta local da interface do Airflow. |
| `POSTGRES_PORT` | `15432` | Porta local do PostgreSQL. |
| `POSTGRES_PASSWORD` | `taxi_local` | Senha do usuário `taxi`. Defina antes da primeira inicialização do banco. |
| `AIRFLOW_UID` | `50000` | Usuário do Airflow no contêiner. No Linux, use o UID de quem criou `data/`. |

Se a porta `8080` estiver em uso, defina `$env:AIRFLOW_PORT = "18080"` no PowerShell antes de subir os serviços e abra [localhost:18080](http://localhost:18080).

## Como executar o pipeline completo

Depois de subir o ambiente, abra a DAG `pipeline_yellow_taxi` no Airflow e clique em **Trigger DAG**. Você também pode rodar o comando abaixo em `engenharia_de_dados`.

```powershell
docker compose exec airflow airflow dags trigger pipeline_yellow_taxi
```

A DAG executa `baixar_bronze`, `tratar_silver`, `carregar_silver` e `criar_gold` nessa ordem. Ela processa janeiro e fevereiro de 2025 na mesma execução. Para cada mês, reaproveita o Parquet original se ele já estiver na Bronze e gera um Parquet separado na Silver. A carga esvazia a tabela de corridas com `TRUNCATE` e importa os dois arquivos com `COPY` em uma única transação.

Na aba **Grid**, confira se as quatro tarefas terminaram com sucesso. O log de `carregar_silver` informa a contagem por arquivo. Os indicadores dos dois meses ficam disponíveis em `gold.vw_daily_taxi_metrics`.

## Como baixar os dados para a camada Bronze

Na interface do Airflow, abra a DAG `baixar_corridas_bronze` e clique em **Trigger DAG**. Você também pode dispará-la pelo terminal, de dentro de `engenharia_de_dados`.

```powershell
docker compose exec airflow airflow dags trigger baixar_corridas_bronze
```

A DAG baixa os dados de Yellow Taxi de janeiro de 2025 e salva o arquivo original em `data/bronze/yellow_tripdata_2025-01.parquet`. O download passa por um arquivo temporário, que só é movido para o destino após a verificação do tamanho informado pelo servidor, quando disponível, e da assinatura Parquet. Execuções seguintes reaproveitam o arquivo se ele já estiver na Bronze com a assinatura esperada. [Fonte dos dados na NYC TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page#2025)

## Estrutura

| Caminho | Finalidade |
| --- | --- |
| `dags/` | [Pipeline completo](dags/pipeline_yellow_taxi.py) e [download avulso de janeiro](dags/baixar_corridas_bronze.py). |
| `notebooks/` | [Tratamento da Silver passo a passo](notebooks/05_tratar_silver.ipynb) e [visualização dos dados da Bronze, Silver e Gold](notebooks/10_analisar_camadas.ipynb). |
| `src/bronze/` | [Download e reaproveitamento dos Parquets originais](src/bronze/baixar.py). |
| `src/silver/` | [Tratamento com PySpark](src/silver/tratar.py) e [carga no PostgreSQL](src/silver/carregar.py). |
| `dbt/` | Configuração e [modelo SQL dos indicadores Gold](dbt/models/vw_daily_taxi_metrics.sql). |
| `sql/` | Criação dos schemas, das tabelas da Silver e consulta por tipo de pagamento. |
| `tests/` | [Testes das regras da Silver](tests/validar_silver.py). |
| `data/bronze/` | Parquet original de cada mês. |
| `data/silver/` | Parquet tratado de cada mês. |

Na primeira inicialização do volume, o PostgreSQL executa os scripts `01`, `02` e `03` de `sql/`. Eles criam os schemas `silver` e `gold`, cadastram os tipos de pagamento e criam a tabela `silver.yellow_taxi_trips`. Os arquivos baixados e gerados em `data/` ficam na máquina que executa o pipeline.

## Como aplicar a referência de pagamentos em um banco existente

Se o volume do PostgreSQL já existia antes da inclusão da tabela, execute em `engenharia_de_dados`:

```powershell
Get-Content -Raw sql/02_ref_payment_type.sql | docker compose exec -T postgres psql -U taxi -d taxi -v ON_ERROR_STOP=1
```

O script usa `UPSERT` com `INSERT ... ON CONFLICT (payment_type) DO UPDATE`. Ao reaplicar o script, ele insere os códigos novos e atualiza a descrição e a validade dos códigos já cadastrados.

| Código | Descrição | Pagamento válido |
| ---: | --- | --- |
| 1 | Credit card | Sim |
| 2 | Cash | Sim |
| 3 | No charge | Não |
| 4 | Dispute | Não |
| 5 | Unknown | Não |
| 6 | Voided trip | Não |

## Como gerar a camada Silver

Com o Parquet da Bronze disponível, execute o notebook do passo 5 com o kernel Python do contêiner. Rode os comandos a partir de `engenharia_de_dados`.

```powershell
docker compose up -d --build
docker compose exec -T airflow jupyter execute --timeout=600 notebooks/05_tratar_silver.ipynb
```

O [notebook](notebooks/05_tratar_silver.ipynb) permite acompanhar a inspeção da Bronze, a contagem antes e depois da deduplicação, a conferência de cada regra, os testes com casos de borda e a releitura do Parquet final. As tabelas exibidas mostram os resultados da execução. A transformação usa funções em [src/silver/tratar.py](src/silver/tratar.py) e salva `data/silver/yellow_tripdata_2025-01.parquet`.

### Regras de tratamento

- Removo as linhas idênticas dentro de cada arquivo mensal.
- A coluna `pickup_date` guarda a data de embarque. `trip_duration_minutes` guarda a diferença entre desembarque e embarque em minutos.
- Marco `is_valid_trip = false` quando o desembarque ocorre no mesmo instante ou antes do embarque, a distância é menor ou igual a zero ou o valor total é negativo. Horários ausentes e valores nulos ou `NaN` de distância ou valor total também invalidam a corrida.
- As corridas inválidas permanecem na Silver para conferência. A coluna `is_duration_anomaly` sinaliza viagens com duração acima de seis horas, independentemente da validade da corrida.

## Como carregar a Silver no PostgreSQL

Com o Parquet da Silver disponível, execute a partir de `engenharia_de_dados`:

```powershell
Get-Content -Raw sql/03_yellow_taxi_trips.sql | docker compose exec -T postgres psql -U taxi -d taxi -v ON_ERROR_STOP=1
docker compose exec -T airflow python -m silver.carregar
```

O PyArrow lê o Parquet em lotes e o psycopg envia as linhas ao PostgreSQL com `COPY`. A carga substitui o conteúdo de `silver.yellow_taxi_trips` pelo arquivo tratado e só confirma a transação depois de conferir a contagem. O Docker Compose também cria a tabela ao inicializar um volume novo do PostgreSQL.

O comando sem argumentos carrega o Parquet de janeiro. Para carregar ambos os meses manualmente, informe os dois caminhos na mesma chamada, como faz a DAG.

```powershell
docker compose exec -T airflow python -m silver.carregar data/silver/yellow_tripdata_2025-01.parquet data/silver/yellow_tripdata_2025-02.parquet
```

## Como criar a view da Gold com dbt

Com os dados da Silver carregados, execute a partir de `engenharia_de_dados`:

```powershell
docker compose exec -T airflow dbt run
```

O dbt cria a view `gold.vw_daily_taxi_metrics` usando [o modelo SQL](dbt/models/vw_daily_taxi_metrics.sql). A view agrupa os registros por `pickup_date` e calcula quatro indicadores diários.

| Indicador | Como é calculado |
| --- | --- |
| `total_trips` | Total de corridas válidas. |
| `total_paid_amount` | Soma do valor das corridas válidas com pagamento válido. |
| `average_ticket` | Valor total pago dividido pela quantidade de corridas válidas com pagamento válido. |
| `average_distance` | Distância média das corridas válidas. |

Em um dia sem pagamentos válidos, o valor total fica em zero e o ticket médio fica `NULL`. Você pode consultar a view pelo terminal ou no pgAdmin, em **Databases → taxi → Schemas → gold → Views → vw_daily_taxi_metrics**.

```powershell
docker compose exec -T postgres psql -U taxi -d taxi -c "SELECT * FROM gold.vw_daily_taxi_metrics ORDER BY pickup_date LIMIT 5;"
```

## Como consultar a quantidade de corridas por tipo de pagamento

No pgAdmin, abra o **Query Tool** do banco `taxi` e execute o conteúdo de [sql/04_corridas_por_tipo_pagamento.sql](sql/04_corridas_por_tipo_pagamento.sql). O `LEFT JOIN` busca a descrição pelo código de pagamento em `silver.ref_payment_type` e mantém todas as corridas da Silver na contagem. Os códigos sem correspondência aparecem como `Sem referência`.

## Visualização dos dados

Criei o [notebook de análise](notebooks/10_analisar_camadas.ipynb) para facilitar a visualização e o entendimento dos dados de janeiro e fevereiro. Os gráficos permitem comparar quantas corridas chegaram na Bronze, quantas foram marcadas como válidas ou inválidas na Silver e como se distribuem os tipos de pagamento. Na Gold, cada um dos quatro indicadores tem seu próprio gráfico.

As células têm resultados salvos para consulta. Para recalcular com os dados locais, execute a DAG completa e, a partir de `engenharia_de_dados`, rode:

```powershell
docker compose exec -T airflow jupyter execute --timeout=600 notebooks/10_analisar_camadas.ipynb
```

## Como testar as regras da Silver

Com o Airflow em execução, rode este comando a partir de `engenharia_de_dados`:

```powershell
docker compose exec -T airflow python tests/validar_silver.py
```

O [script de testes](tests/validar_silver.py) usa `assert` e corridas de exemplo para conferir a deduplicação, os horários, a distância, o valor da corrida, o limite de seis horas e as colunas calculadas. Os testes rodam em memória e dispensam os Parquets e o PostgreSQL.

## Resultado da execução validada

| Parquet de origem | Corridas carregadas na Silver | Válidas | Inválidas | Anomalias de duração |
| --- | ---: | ---: | ---: | ---: |
| Janeiro de 2025 | 3.475.226 | 3.324.463 | 150.763 | 1.203 |
| Fevereiro de 2025 | 3.577.543 | 3.422.020 | 155.523 | 1.133 |
| **Total** | **7.052.769** | **6.746.483** | **306.286** | **2.336** |

As quatro tarefas da DAG e os oito testes da Silver passaram. Conferi as contagens de cada Parquet no PostgreSQL e comparei os quatro indicadores da Gold com uma consulta independente. A view retornou 61 datas de embarque, incluindo algumas datas que já vieram fora do mês indicado no nome do arquivo original.

Na execução de validação, janeiro foi reaproveitado e fevereiro foi baixado. Em seguida, confirmei o reaproveitamento dos dois arquivos com o acesso de download bloqueado no teste.

## Como parar o ambiente

```powershell
docker compose down
```

Os volumes do PostgreSQL e do Airflow preservam os dados entre execuções. Os arquivos em `data/` ficam na pasta do projeto.
