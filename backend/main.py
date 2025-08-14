from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
from typing import Dict, Any, List
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

app = FastAPI(title="Dashboard API", version="1.0.0")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class DataRequest(BaseModel):
    data: List[Dict[str, Any]]
    source: str

class AIRequest(BaseModel):
    prompt: str
    data: List[Dict[str, Any]]

@app.post("/process_data")
async def process_data(request: DataRequest):
    try:
        df = pd.DataFrame(request.data)
        
        summary = {
            "rows": len(df),
            "columns": list(df.columns),
            "numeric_columns": df.select_dtypes(include=['number']).columns.tolist(),
            "categorical_columns": df.select_dtypes(include=['object']).columns.tolist(),
            "source": request.source
        }
        
        return {"status": "success", "summary": summary, "data": request.data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/ask_ai")
async def ask_ai(request: AIRequest):
    try:
        df = pd.DataFrame(request.data)
        
        system_prompt = f"""
        Você é um assistente especializado em análise de dados. 
        Os dados têm {len(df)} linhas e as colunas: {list(df.columns)}.
        Colunas numéricas: {df.select_dtypes(include=['number']).columns.tolist()}
        Colunas categóricas: {df.select_dtypes(include=['object']).columns.tolist()}
        
        Baseado no prompt do usuário, gere código Python usando plotly para criar visualizações.
        Retorne apenas o código Python válido que pode ser executado.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.prompt}
            ]
        )
        
        code = response.choices[0].message.content
        
        # Executar código gerado pela IA
        local_vars = {"df": df, "px": px, "go": go}
        exec(code, {"__builtins__": {}}, local_vars)
        
        fig = local_vars.get('fig')
        if fig:
            chart_json = fig.to_json()
            return {"status": "success", "chart": chart_json, "code": code}
        else:
            return {"status": "error", "message": "Nenhum gráfico foi gerado"}
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}