# Desafios técnicos de estágio

Comecei pelo desafio de Desenvolvimento Full Stack e depois passei para o de Engenharia de Dados. Em cada etapa, organizei o código e documentei como conferir os resultados.

## Desenvolvimento Full Stack

Resolvi as 20 questões separadamente, usando Python, SQL, React e JavaScript conforme cada caso. Executei os exemplos e reuni as explicações e os prints dos resultados no README do desafio. [README de Desenvolvimento Full Stack](dev_full_stack/README.md)

## Engenharia de Dados

Montei o ambiente com Docker Compose e construí o pipeline em etapas, do download dos dados originais até os indicadores no PostgreSQL. Usei PySpark para tratar os dados, Airflow para executar o fluxo e dbt para criar a view final. Depois, rodei os testes da Silver e validei o pipeline com dois meses de dados. [README de Engenharia de Dados](engenharia_de_dados/README.md)

## Guia rápido

Clone o repositório e entre na pasta do projeto.

```powershell
git clone https://github.com/CaioMathews/desafios_tecnicos.git
cd desafios_tecnicos
```

### Desenvolvimento Full Stack

A partir da raiz do repositório, rode estes exemplos com Python 3.10 ou superior e Node.js 24.

```powershell
cd dev_full_stack
python questoes/Q1.py
node questoes/Q19.js
```

Os comandos das demais questões, incluindo SQL e React, estão no [guia de execução do Full Stack](dev_full_stack/README.md#como-executar-os-exemplos).

### Engenharia de Dados

Com o Docker Desktop aberto, rode os comandos abaixo a partir da raiz do repositório. No Linux, veja primeiro a [configuração do ambiente](engenharia_de_dados/README.md#como-subir-o-ambiente).

```powershell
cd engenharia_de_dados
docker compose up -d --build
```

Quando a [interface do Airflow](http://localhost:8080) estiver disponível, dispare a DAG completa.

```powershell
docker compose exec airflow airflow dags trigger pipeline_yellow_taxi
```

Depois que as quatro tarefas terminarem com sucesso, rode os testes e confira o total na Gold.

```powershell
docker compose exec -T airflow python tests/validar_silver.py
docker compose exec -T postgres psql -U taxi -d taxi -c "SELECT COUNT(*) AS datas, SUM(total_trips) AS corridas_validas FROM gold.vw_daily_taxi_metrics;"
```

O resultado esperado é de 8 testes aprovados, 61 datas e 6.746.483 corridas válidas. Para ver os gráficos, abra o [notebook de análise](engenharia_de_dados/notebooks/10_analisar_camadas.ipynb). Ao terminar, rode `docker compose down` na pasta `engenharia_de_dados`.
