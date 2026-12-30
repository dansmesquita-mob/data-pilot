import os
import json
from decimal import Decimal

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from src.metricas import ( receita_total, 
                           total_pedidos, 
                           ticket_medio,
                           receita_por_mes,
                           pedidos_concluidos,
                           produtos_vendidos,
                           taxa_cancelamento,
                           clientes_unicos
                        )


DEFAULT_MODEL = "openrouter/frees"


def criar_contexto_dados(df: pd.DataFrame) -> dict[str, object]:
    receita_filtrada_mes = receita_por_mes(df).to_dict(orient="records")
    return {
        "completed_orders": len(pedidos_concluidos(df)),
        "total_revenue": float(receita_total(df)),
        "total_orders": total_pedidos(df),
        "products_sold": produtos_vendidos(df),
        "unique_clients": clientes_unicos(df),
        "average_ticket_value": float(ticket_medio(df)),
        "cancellation_rate": taxa_cancelamento(df),
        "monthly_revenue": receita_filtrada_mes
    }

def criar_prompt(questao: str, dados_contexto: dict[str, object]) -> str:
    dados = json.dumps(dados_contexto, ensure_ascii=False, default=_json_default)
    return f"""
                You are a sales data assistant.
                Answer in Brazilian Portuguese, clearly and without inventing data.
                Use only the calculated data below. If it is not enough to answer, say that you do not know based on the provided data.

                Question: {questao}
                Calculated data: {dados}
            """

def chamar_openrouter(questao: str, df: dict[str, object]) -> str:
    _ = load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Defina OPENROUTER_API_KEY para conversar com os dados"
    try:
        with OpenRouter(api_key=api_key) as cliente:
            resposta = cliente.chat.send(
                model=os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
                messages=[
                    {
                        "role":"user",
                        "content": criar_prompt(questao, criar_contexto_dados(df))
                    }
                ],
            )
            conteudo = resposta.choices[0].message.content
            if isinstance(conteudo, str):
                return conteudo
            return "O modelo não retornou uma resposta válida. Tente novamente."
    except Exception as exc:
        print(exc)
        return "Não foi possível conectar ao OpenRouter. Tente novamente"

def _json_default(valor: object) -> str:
    if isinstance(valor, Decimal):
        return str(valor)
    raise TypeError(f"Unsupported value: {type(valor).__name__}")