from src.app import main, data_chat
from src.pipeline import executar_etl
import os

#Verificar se arquivo normalizado já existe na inicialização

if not os.path.exists("dados_processados/vendas_limpas.csv"):
    executar_etl()

main()