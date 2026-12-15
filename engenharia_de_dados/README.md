# Desafio de engenharia de dados

O ambiente local usa PostgreSQL para armazenar os dados, psycopg para conectar o Python ao banco, PySpark para tratar os arquivos Parquet e Airflow para orquestrar o pipeline. O Airflow roda em modo standalone e o Spark executa localmente no mesmo contêiner.

O `requirements.txt` reúne as dependências Python do Airflow e do notebook. O Dockerfile instala o dbt em um ambiente virtual dentro do mesmo contêiner, pois ele e o Airflow usam versões diferentes de `protobuf`.

## Como subir o ambiente

Com o Docker Desktop aberto, execute os comandos abaixo a partir da raiz do repositório.

```powershell
cd engenharia_de_dados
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

Se a porta `8080` estiver em uso, defina `$env:AIRFLOW_PORT = "18080"` no PowerShell antes de subir os serviços e abra [localhost:18080](http://localhost:18080).

## Como executar o pipeline completo

Depois de subir o ambiente, abra a DAG `pipeline_yellow_taxi` no Airflow e clique em **Trigger DAG**. Você também pode rodar o comando abaixo em `engenharia_de_dados`.

```powershell
docker compose exec airflow airflow dags trigger pipeline_yellow_taxi
```

A DAG executa `baixar_bronze`, `tratar_silver`, `carregar_silver` e `criar_gold` nessa ordem. Ela processa janeiro e fevereiro de 2025 na mesma execução. Para cada mês, reaproveita o Parquet original se ele já estiver na Bronze e gera um Parquet separado na Silver. A carga substitui o conteúdo da tabela pelos dois arquivos em uma única transação.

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
| `dags/` | DAGs do Airflow. |
| `notebooks/` | Notebooks de execução e conferência das etapas do pipeline. |
| `src/bronze/` | Download dos dados brutos. |
| `src/silver/` | Tratamento e validação dos dados da Silver. |
| `dbt/` | Configuração e modelo SQL da camada Gold. |
| `sql/` | Scripts de inicialização do banco e consultas analíticas. No primeiro uso do volume, o PostgreSQL cria os schemas `silver` e `gold` e carrega `silver.ref_payment_type`. |
| `tests/` | Testes das regras do pipeline. |
| `data/bronze/` | Arquivo Parquet original. |
| `data/silver/` | Arquivos tratados. |

## Como aplicar a referência de pagamentos em um banco existente

Se o volume do PostgreSQL já existia antes da inclusão da tabela, execute em `engenharia_de_dados`:

```powershell
Get-Content -Raw sql/02_ref_payment_type.sql | docker compose exec -T postgres psql -U taxi -d taxi -v ON_ERROR_STOP=1
```

O script pode ser reaplicado. Cada tipo de pagamento é identificado pelo código `payment_type`.

## Como gerar a camada Silver

Com o Parquet da Bronze disponível, execute o notebook do passo 5 com o kernel Python do contêiner. Rode os comandos a partir de `engenharia_de_dados`.

```powershell
docker compose up -d --build
docker compose exec -T airflow jupyter execute --timeout=600 notebooks/05_tratar_silver.ipynb
```

O [notebook](notebooks/05_tratar_silver.ipynb) permite acompanhar a inspeção da Bronze, a contagem antes e depois da deduplicação, a conferência de cada regra, os testes com casos de borda e a releitura do Parquet final. As tabelas exibidas mostram os resultados da execução. A transformação usa funções em [src/silver/tratar.py](src/silver/tratar.py) e salva `data/silver/yellow_tripdata_2025-01.parquet`.

As corridas inválidas ficam no arquivo com `is_valid_trip = false`. O indicador `is_duration_anomaly` sinaliza durações acima de seis horas separadamente.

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

O dbt cria a view `gold.vw_daily_taxi_metrics` usando [o modelo SQL](dbt/models/vw_daily_taxi_metrics.sql). A contagem e a distância média consideram todas as corridas válidas. A soma e o ticket médio consideram as corridas válidas com pagamento válido. Em um dia sem pagamentos válidos, a soma fica em zero e o ticket médio fica `NULL`.

```powershell
docker compose exec -T postgres psql -U taxi -d taxi -c "SELECT * FROM gold.vw_daily_taxi_metrics ORDER BY pickup_date LIMIT 5;"
```

## Como consultar a quantidade de corridas por tipo de pagamento

No pgAdmin, abra o **Query Tool** do banco `taxi` e execute o conteúdo de [sql/04_corridas_por_tipo_pagamento.sql](sql/04_corridas_por_tipo_pagamento.sql). A consulta conta todas as corridas da Silver. Os códigos ausentes na tabela de pagamentos aparecem como `Sem referência`.

## Como testar as regras da Silver

Execute a partir de `engenharia_de_dados`:

```powershell
docker compose run --rm -T --no-deps --entrypoint python airflow tests/validar_silver.py
```

O [script de testes](tests/validar_silver.py) usa `assert` e corridas de exemplo para conferir a deduplicação, os horários, a distância, o valor da corrida, o limite de seis horas e as colunas calculadas. Os testes rodam em memória e dispensam os Parquets e o PostgreSQL.

## Como parar o ambiente

```powershell
docker compose down
```

Os volumes do PostgreSQL e do Airflow preservam os dados entre execuções. Os arquivos em `data/` ficam na pasta do projeto.
