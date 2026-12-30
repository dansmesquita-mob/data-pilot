import pandas as pd
import os

def executar_etl():
    #Extract
    print("Extraindo vendas...")
    df = pd.read_csv("dados/vendas.csv")
    print(df.head())
    print(df.shape)
    print(df.dtypes)

    #Transform
    print("Transformando vendas...")
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["mes"] = df["data"].dt.to_period("M").astype(str)
    df["status"] = df["status"].str.strip().str.lower()
    df = df.drop_duplicates()
    df["receita"] = df["quantidade"] * df["preco_unitario"]

    #Loading
    print("Carregando vendas...")
    os.makedirs("dados_processados", exist_ok=True)
    df.to_csv("dados_processados/vendas_limpas.csv", index=False, decimal=",", sep=";")
    print("Dados processados com sucesso!")