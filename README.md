# 🚀 ETL Pipeline: Processamento de Alta Volumetria (Bilhões de Linhas)

## 📌 Contextualização do Projeto

Ao me debruçar nos estudos sobre processamento de dados, vi-me diante da seguinte problemática: a necessidade de carregar em um banco de dados PostgreSQL uma carga superior a um bilhão de registros. Este volume trazia o histórico de inadimplência de títulos para pagamento acumulado ao longo de 5 anos.

O objetivo central deste projeto foi extrair esse histórico, originalmente hospedado em um banco de dados transacional de um ERP, e integrá-lo ao nosso Data Warehouse (DW). O foco principal foi garantir uma performance de consulta superior, modelando as tabelas no DW no melhor formato possível para possibilitar execuções rápidas e eficientes para o time de análise.

## 🛠️ Soluções de Engenharia Implementadas

Para viabilizar a carga e garantir a eficiência nas leituras futuras, implementei as seguintes estratégias:

1. **Tabelas Particionadas:** Estruturei o banco de dados com partições trimestrais. Isso permite consultas mais granulares e facilita a manutenção dos dados.
2. **Resiliência de Carga (Checkpointing):** O processo de ingestão foi desenhado para que, em caso de quedas de conexão, o progresso não seja perdido, permitindo retomar a carga de onde parou.
3. **Windowing Temporal:** No código Python, a extração é feita via janelas de tempo deslizantes, evitando o sobrecarregamento do banco de origem (ERP).
4. **Gestão de Memória:** Uso de processamento em lotes (*batch processing*) com `execute_values`, garantindo que o consumo de RAM permaneça estável mesmo diante de bilhões de linhas.



## 💻 Tecnologias Utilizadas

* **Linguagem:** Python 3.x
* **Banco de Dados de Origem:** ERP (SQL)
* **Banco de Dados de Destino:** PostgreSQL (DW)
* **Bibliotecas Principais:** `psycopg2`, `python-dotenv`, `dateutil`

## 📂 Estrutura do Projeto

* `main.py`: Script principal contendo a lógica de ETL.
* `.env.example`: Modelo de configuração para variáveis de ambiente (credenciais).
* `.gitignore`: Proteção para arquivos sensíveis e temporários.
* `requirements.txt`: Lista de dependências do projeto.

## ⚙️ Como Executar

1. Clone o repositório.
2. Crie um arquivo `.env` baseado no `.env.example` e preencha suas credenciais.
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt