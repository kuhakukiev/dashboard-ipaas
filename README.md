# Dashboard Interativo com IA e n8n

Sistema de dashboard que integra múltiplas fontes de dados através do n8n e gera visualizações automaticamente usando IA.

## Arquitetura

- **Frontend**: Streamlit (Interface do usuário)
- **Backend**: FastAPI (API de processamento e IA)
- **iPaaS**: n8n (Orquestração de dados)
- **IA**: OpenAI GPT (Geração de visualizações)

## Instalação

1. Clone o repositório
2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure as variáveis de ambiente:
```bash
cp .env.example .env
# Edite o arquivo .env com suas credenciais
```

## Execução

### Backend (FastAPI)
```bash
python run_backend.py
```

### Frontend (Streamlit)
```bash
python run_frontend.py
```

### n8n
```bash
npx n8n
```

## Uso

1. Configure suas fontes de dados no n8n
2. Importe o workflow de exemplo (`n8n/workflow-example.json`)
3. Acesse o dashboard em `http://localhost:8501`
4. Digite comandos em linguagem natural para gerar visualizações

## Exemplos de Comandos

- "Crie um gráfico de barras das vendas por região"
- "Mostre a evolução temporal dos dados"
- "Faça um gráfico de pizza das categorias"
- "Compare os valores entre os meses"

## Estrutura do Projeto

```
├── backend/
│   └── main.py          # API FastAPI
├── frontend/
│   └── dashboard.py     # Interface Streamlit
├── n8n/
│   └── workflow-example.json  # Exemplo de workflow
├── requirements.txt     # Dependências
├── run_backend.py      # Script para executar backend
├── run_frontend.py     # Script para executar frontend
└── README.md           # Este arquivo
```