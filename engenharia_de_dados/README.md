# Desafio de engenharia de dados

O ambiente local usa PostgreSQL para armazenar os dados, psycopg para conectar o Python ao banco, PySpark para tratar os arquivos Parquet e Airflow para orquestrar o pipeline. O Airflow roda em modo standalone e o Spark executa localmente no mesmo contêiner.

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

No PowerShell, defina uma variável antes de subir os serviços, por exemplo `$env:AIRFLOW_PORT = "8081"`.

## Estrutura

| Caminho | Finalidade |
| --- | --- |
| `dags/` | DAGs do Airflow. |
| `src/` | Código Python de extração, tratamento e carga. |
| `sql/` | Scripts de inicialização do banco e consultas analíticas. O banco cria os schemas `silver` e `gold` no primeiro uso do volume. |
| `tests/` | Testes das regras do pipeline. |
| `data/bronze/` | Arquivo Parquet original. |
| `data/silver/` | Arquivos tratados. |

## Como parar o ambiente

```powershell
docker compose down
```

Os volumes do PostgreSQL e do Airflow preservam os dados entre execuções. Os arquivos em `data/` ficam na pasta do projeto.
