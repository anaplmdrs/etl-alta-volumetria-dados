import os
import psycopg2
import logging
from dotenv import load_dotenv # pip install python-dotenv
from psycopg2.extras import execute_values
from datetime import date
from dateutil.relativedelta import relativedelta

load_dotenv()

QUERY_EXTRACAO = """ 
            SELECT 
                id_cliente,
                id_agrupador,
                id_titulo,
                valortotal,
                saldo,
                valor_corte,
                dt_emissao,
                dt_vencimento,
                dt_vencimento_orig,
                dt_competencia,
                dt_baixa,
                dt_pag,
                dt_ultimo_dia_mes,
                id_natureza,
                id_operacao,
                id_banco,
                id_contrato,
                id_cidade,
                id_conta_transitoria,
                periodo_dias_atual,
                periodo_dias_corte
            FROM tabela_banco
                WHERE data_emissao >= %s AND data_emissao < %s """

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")

def gerar_periodos_trimestrais(data_inicio: date, data_fim: date):
    periodos = []
    atual = data_inicio

    while atual < data_fim:
        proximo = atual + relativedelta(months=3)
        periodos.append((atual, proximo))
        atual = proximo

    return periodos

def rodar_etl():

    periodos = gerar_periodos_trimestrais(
        date(2020, 7, 1),
        date.today()
    )

    conn_erp = psycopg2.connect(host=os.getenv("ERP_HOST"),
                                    dbname=os.getenv("ERP_DB"),
                                    user=os.getenv("ERP_USER"),
                                    password=os.getenv("ERP_PASS")
        )
    conn_dw = psycopg2.connect (dbname = os.getenv("DW_DB"),
                                    user = os.getenv("DW_USER"),
                                    password = os.getenv("DW_PASS"),
                                    host = os.getenv("DW_HOST"),  
                                    port = os.getenv("DW_PORT")
        )

    c_erp = conn_erp.cursor()
    c_dw = conn_dw.cursor()

    INSERT_SQL = """
        INSERT INTO tabela_dw (hr_atualiza,
            id_cliente,
            id_agrupador,
            id_titulo,
            valortotal,
            saldo,
            valor_corte,
            dt_emissao,
            dt_vencimento,
            dt_vencimento_orig,
            dt_competencia,
            dt_baixa,
            dt_pag,
            dt_ultimo_dia_mes,
            id_natureza,
            id_operacao,
            id_banco,
            id_contrato,
            id_cidade,
            id_conta_transitoria,
            periodo_dias_atual,
            periodo_dias_corte
        ) VALUES %s
    """

    try:
        for inicio, fim in periodos:
            logging.info(f"Processando {inicio} até {fim}")

            c_erp.execute(QUERY_EXTRACAO, (inicio, fim))
            rows = c_erp.fetchall()

            if not rows:
                logging.info("Nenhum dado no período")
                continue

            execute_values(
                c_dw,
                INSERT_SQL,
                rows,
                page_size=50000
            )

            conn_dw.commit()
            logging.info("✔ Período carregado")

    except Exception as e:
        conn_dw.rollback()
        logging.error(f"Erro fatal: {e}")
        raise
    finally:
        c_erp.close()
        c_dw.close()
        conn_erp.close()
        conn_dw.close()


if __name__ == "__main__":
    rodar_etl()