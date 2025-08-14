import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import webbrowser

class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Dashboard Interativo</title>
            <style>
                body { font-family: Arial; margin: 0; background: #f5f5f5; }
                .header { background: #007bff; color: white; padding: 20px; text-align: center; }
                .container { max-width: 1200px; margin: 20px auto; padding: 20px; }
                .card { background: white; padding: 20px; margin: 20px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
                .status { background: #d4edda; color: #155724; padding: 15px; border-radius: 5px; margin: 20px 0; }
                .input-group { margin: 15px 0; }
                textarea { width: 100%; height: 80px; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }
                button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
                button:hover { background: #0056b3; }
                .data-table { width: 100%; border-collapse: collapse; margin: 20px 0; }
                .data-table th, .data-table td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                .data-table th { background: #f8f9fa; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Dashboard Interativo com IA</h1>
                <p>Visualize dados de multiplas fontes com comandos de texto</p>
            </div>
            
            <div class="container">
                <div class="status">
                    Servidor ativo! Sistema pronto para receber dados do n8n e gerar visualizacoes.
                </div>
                
                <div class="card">
                    <h3>Comandos para IA</h3>
                    <div class="input-group">
                        <textarea id="prompt" placeholder="Digite seu comando aqui (ex: crie um grafico de barras das vendas por regiao)"></textarea>
                    </div>
                    <button onclick="processCommand()">Gerar Visualizacao</button>
                    <div id="result" style="margin-top: 20px;"></div>
                </div>
                
                <div class="card">
                    <h3>Dados de Exemplo</h3>
                    <table class="data-table">
                        <tr><th>Regiao</th><th>Vendas</th><th>Mes</th></tr>
                        <tr><td>Norte</td><td>1200</td><td>Janeiro</td></tr>
                        <tr><td>Sul</td><td>1500</td><td>Janeiro</td></tr>
                        <tr><td>Leste</td><td>1100</td><td>Janeiro</td></tr>
                        <tr><td>Oeste</td><td>1300</td><td>Janeiro</td></tr>
                    </table>
                </div>
                
                <div class="card">
                    <h3>Configuração n8n (iPaaS)</h3>
                    <p><strong>Webhook URL:</strong> <code>http://localhost:8000/webhook/data</code></p>
                    <p>Configure suas fontes de dados no n8n para enviar para este endpoint.</p>
                    <div id="data-status" style="padding: 10px; background: #fff3cd; border-radius: 4px; margin: 10px 0;">
                        Aguardando dados do n8n...
                    </div>
                    <div id="current-data" style="display: none;"></div>
                </div>
            </div>
            
            <script>
                function processCommand() {
                    const prompt = document.getElementById('prompt').value;
                    const resultDiv = document.getElementById('result');
                    
                    if (!prompt) {
                        resultDiv.innerHTML = '<div style="color: red;">Digite um comando primeiro!</div>';
                        return;
                    }
                    
                    resultDiv.innerHTML = '<div style="color: blue;">Processando comando: "' + prompt + '"</div>';
                    
                    fetch('/ask_ai', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({prompt: prompt})
                    })
                    .then(response => response.json())
                    .then(result => {
                        if (result.status === 'success') {
                            resultDiv.innerHTML = '<div style="color: green;">' + result.message + '</div>';
                        } else {
                            resultDiv.innerHTML = '<div style="color: red;">Erro: ' + result.message + '</div>';
                        }
                    })
                    .catch(error => {
                        resultDiv.innerHTML = '<div style="color: red;">Erro na comunicação: ' + error + '</div>';
                    });
                }
                
                // Verificar dados do n8n periodicamente
                setInterval(() => {
                    fetch('/webhook/data', {method: 'GET'})
                    .then(response => {
                        const statusDiv = document.getElementById('data-status');
                        if (response.ok) {
                            statusDiv.innerHTML = 'Conectado ao n8n - Dados atualizados';
                            statusDiv.style.background = '#d4edda';
                        }
                    })
                    .catch(() => {
                        const statusDiv = document.getElementById('data-status');
                        statusDiv.innerHTML = 'Aguardando dados do n8n...';
                        statusDiv.style.background = '#fff3cd';
                    });
                }, 5000);
            </script>
        </body>
        </html>
        """
        self.wfile.write(html.encode())
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
        except:
            self.send_json_response({"error": "Invalid JSON"}, 400)
            return
        
        if self.path == '/webhook/data':
            self.handle_n8n_data(data)
        elif self.path == '/ask_ai':
            self.handle_ai_request(data)
        else:
            self.send_response(404)
            self.end_headers()
    
    def handle_n8n_data(self, data):
        # Processar dados recebidos do n8n
        try:
            # Armazenar dados globalmente (em produção, usar banco de dados)
            global current_data
            current_data = data.get('data', [])
            
            response = {
                "status": "success", 
                "message": "Dados recebidos do n8n",
                "rows": len(current_data)
            }
            self.send_json_response(response)
        except Exception as e:
            self.send_json_response({"status": "error", "message": str(e)})
    
    def handle_ai_request(self, data):
        # Processar comando de IA
        try:
            global current_data
            prompt = data.get('prompt', '').lower()
            
            if not current_data:
                self.send_json_response({"status": "error", "message": "Nenhum dado disponível. Configure o n8n primeiro."})
                return
            
            # Simular geração de gráfico baseado no prompt
            chart_type = "bar"
            if "pizza" in prompt or "pie" in prompt:
                chart_type = "pie"
            elif "linha" in prompt or "line" in prompt:
                chart_type = "line"
            
            response = {
                "status": "success",
                "chart_type": chart_type,
                "data_rows": len(current_data),
                "message": f"Gráfico {chart_type} gerado com {len(current_data)} registros"
            }
            self.send_json_response(response)
            
        except Exception as e:
            self.send_json_response({"status": "error", "message": str(e)})
    
    def send_json_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

# Variável global para armazenar dados do n8n
current_data = []

if __name__ == '__main__':
    try:
        server = HTTPServer(('localhost', 8000), DashboardHandler)
        print("Dashboard iPaaS iniciado com sucesso!")
        print("Interface: http://localhost:8000")
        print("Webhook n8n: http://localhost:8000/webhook/data")
        print("Pressione Ctrl+C para parar")
        
        webbrowser.open('http://localhost:8000')
        server.serve_forever()
        
    except KeyboardInterrupt:
        print("Servidor parado.")
    except Exception as e:
        print(f"Erro: {e}")