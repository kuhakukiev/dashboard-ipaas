from fastapi import FastAPI
import pandas as pd
import plotly.express as px
import json
from typing import Dict, Any, List

app = FastAPI(title="Dashboard API", version="1.0.0")

@app.post("/process_data")
async def process_data(data: Dict[str, Any]):
    try:
        df = pd.DataFrame(data.get("data", []))
        
        summary = {
            "rows": len(df),
            "columns": list(df.columns),
            "source": data.get("source", "unknown")
        }
        
        return {"status": "success", "summary": summary, "data": data.get("data", [])}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/ask_ai")
async def ask_ai(request: Dict[str, Any]):
    try:
        df = pd.DataFrame(request.get("data", []))
        prompt = request.get("prompt", "")
        
        # Gráfico simples baseado no prompt
        if "barras" in prompt.lower() or "bar" in prompt.lower():
            if len(df.columns) >= 2:
                fig = px.bar(df, x=df.columns[0], y=df.columns[1])
            else:
                fig = px.bar(df, y=df.columns[0])
        elif "pizza" in prompt.lower() or "pie" in prompt.lower():
            if len(df.columns) >= 2:
                fig = px.pie(df, names=df.columns[0], values=df.columns[1])
            else:
                fig = px.pie(df, names=df.columns[0])
        else:
            # Gráfico padrão
            if len(df.columns) >= 2:
                fig = px.scatter(df, x=df.columns[0], y=df.columns[1])
            else:
                fig = px.histogram(df, x=df.columns[0])
        
        chart_json = fig.to_json()
        return {"status": "success", "chart": chart_json, "code": "# Gráfico gerado automaticamente"}
            
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}