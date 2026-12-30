# DataPilot
 
Painel de vendas em Streamlit com um chat que responde perguntas sobre os dados em português. O modelo de linguagem não calcula nada por conta própria: ele chama funções Python do projeto e responde com o resultado delas.
 
## O que o DataPilot faz
 
O app tem duas páginas:
 
- **Painel:** receita total, número de pedidos, ticket médio, receita média por cliente, gráfico de receita por mês e ranking das 5 cidades com maior receita. Dá para filtrar por categoria na barra lateral.
- **Converse com os dados:** chat que consulta os indicadores e responde perguntas como "qual foi o melhor mês?" ou "qual é a taxa de cancelamento?". O chat sempre usa a base completa, sem o filtro de categoria do painel.
 
As métricas de receita, pedidos e clientes consideram apenas pedidos com status `concluido`. A taxa de cancelamento considera todos os pedidos.
 
## De onde vêm os dados
 
Os dados vêm do arquivo `dados/vendas.csv`, incluído no repositório, com 500 pedidos de janeiro a dezembro de 2025. Cada linha é um pedido:
 
| Coluna | Descrição |
|---|---|
| `pedido_id` | Identificador do pedido |
| `data` | Data do pedido (`AAAA-MM-DD`) |
| `produto` | Nome do produto |
| `categoria` | Categoria do produto |
| `cliente_id` | Identificador do cliente |
| `cidade` | Cidade |
| `canal` | Canal de venda (site, aplicativo, marketplace ou loja física) |
| `quantidade` | Unidades vendidas |
| `preco_unitario` | Preço por unidade, em reais |
| `status` | `concluido` ou `cancelado` |
 
Antes de chegar ao painel, o arquivo passa por um ETL (`src/pipeline.py`) que:
 
1. converte as datas e cria a coluna `mes`;
2. padroniza o `status`, que na origem mistura maiúsculas e minúsculas;
3. remove linhas duplicadas;
4. calcula `receita` (`quantidade` × `preco_unitario`);
5. salva o resultado em `dados_processados/vendas_limpas.csv`.
 
O ETL só roda quando o arquivo processado não existe. Se você alterar o `vendas.csv`, apague `dados_processados/vendas_limpas.csv` e reinicie o app.
 
## Como instalar
 
Requer Python 3.12 ou superior.
 
```bash
git clone https://github.com/dansmesquita-mob/data-pilot.git
cd data-pilot
python -m venv venv
```
 
Ative o ambiente virtual:
 
```bash
# Windows (PowerShell)
venv\Scripts\Activate.ps1
 
# Linux e macOS
source venv/bin/activate
```
 
Instale as dependências:
 
```bash
pip install -r requirements.txt
```
 
## Como configurar o `.env`
 
Copie o arquivo de exemplo:
 
```bash
# Windows (PowerShell)
Copy-Item .env.example .env
 
# Linux e macOS
cp .env.example .env
```
 
Edite o `.env`:
 
```env
OPENROUTER_API_KEY="sua-chave"
OPENROUTER_MODEL="openrouter/free"
```
 
| Variável | Obrigatória | Descrição |
|---|---|---|
| `OPENROUTER_API_KEY` | Só para o chat | Chave criada em [openrouter.ai/keys](https://openrouter.ai/keys) |
| `OPENROUTER_MODEL` | Não | Modelo usado no chat. Precisa aceitar chamada de ferramentas. Padrão: `openrouter/free` |
 
O painel funciona sem a chave. O `.env` está no `.gitignore` e não deve ser enviado ao repositório.
 
## Como rodar
 
Na raiz do projeto:
 
```bash
streamlit run main.py
```
 
O app abre em `http://localhost:8501`.
 
## Ferramentas que o modelo pode chamar
 
Definidas em `src/llm.py`. Nenhuma recebe parâmetros, e todas usam as funções de `src/metricas.py`.
 
| Ferramenta | O que retorna |
|---|---|
| `vendas_sumarizadas` | Receita total, pedidos concluídos, produtos vendidos, clientes únicos, ticket médio e receita média por cliente |
| `receita_por_mes` | Receita dos pedidos concluídos em cada mês |
| `taxa_cancelamento` | Percentual de pedidos cancelados sobre o total |
| `receita_top_5_cidades` | As 5 cidades com maior receita |
 
A cada pergunta:
 
1. o modelo recebe a pergunta e a lista de ferramentas;
2. escolhe quais chamar, e o app executa as funções e devolve os resultados em JSON;
3. o modelo escreve a resposta com esses dados ou pede outra ferramenta.
 
São no máximo 3 rodadas por pergunta. Cada pergunta é independente: o histórico aparece na tela, mas não é enviado ao modelo.
 
## Melhorias implementadas
 
Foram implementadas todas as melhorias propostas:
 
- **Taxa de cancelamento:** nova métrica, disponível no chat pela ferramenta `taxa_cancelamento`.
- **Receita média por cliente:** novo cartão no painel, também incluído na ferramenta `vendas_sumarizadas`.
- **Top 5 cidades por receita:** novo gráfico de ranking no painel e nova ferramenta `receita_top_5_cidades` no chat.
 
## Estrutura do projeto
 
```
data-pilot/
├── .streamlit/config.toml    # tema do app
├── dados/vendas.csv          # dados de origem
├── dados_processados/        # saída do ETL
├── src/
│   ├── app.py                # páginas do painel e do chat
│   ├── llm.py                # ferramentas e integração com o OpenRouter
│   ├── metricas.py           # cálculo dos indicadores
│   └── pipeline.py           # ETL
├── .env.example
├── main.py                   # ponto de entrada
└── requirements.txt
```