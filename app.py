from flask import Flask, request

app = Flask(__name__)

@app.route("/")
def inicio():
    return """
    <h1>Página inicial</h1>
    <p>Teste acessar uma rota inexistente, como <a href="/nao-existe">/nao-existe</a><p>
"""

@app.route("/erro-teste")
def erro_teste(): 
    resultado = 10 / 0
    return str(resultado)

@app.errorhandler(404)
def pagina_nao_encontrada(erro):
    caminho_tentado = request.path
    return f"""
    <div style="font-family: Arial, sans-serif; text-align: center;
    margin-top: 60px;">
    <h2>Ops! Página não encontrada</h2>
    <p>O endereço <strong><code>{caminho_tentado}</code></strog>não existe neste servidor.</p>
    <p style="color: #666; font-size: 14px;">Detalhe técnico:{erro}</p>
    <br>
    <a href"/" style="padding: 10px 20px; backgroud-color:#0275d8; color:white; text-decoration: none; border-radius: 5px;"> Voltar para o Início
    </a>
    </div>
""", 404

@app.errorhandler(500)
def erro_interno(erro):
    return"""
        <div style="font-family: Arial, sans-serif; text-align: center; margin-top: 60px;">
        <h1 style="font-size: 72px; color: #f0ad4e; margin-bottom: 10px;>500</h1>
        <h2>Erro interno no servidor</h2>
        <p>
            Ocorreu uma falha ao processar a solicitação.
            Tente novamente mais tarde.
        </p>
        <br>
        <a href="/" style="padding: 10px 20px; background-color: #5bc0de; color: white; text-decoration: none; border-radius: 5px;"> Voltar parao o Início
        </a>
        </div>
""", 500

if __name__ == "__main__":
    app.run(debug=True)