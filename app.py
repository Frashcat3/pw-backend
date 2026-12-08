from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

cadastros = []

NOMES_CURSOS = {
    "web": "Programação Web",
    "ia": "Inteligência Artificial",
    "design": "Design"
}

@app.route("/")
def inicio():
    return redirect(url_for("cadastro"))

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    erro = None
    
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip()
        idade_str = request.form.get("idade", "")
        curso_codigo = request.form.get("curso", "")

        if not nome or not email or not idade_str or curso_codigo not in NOMES_CURSOS:
            erro = "Preencha todos os campos corretamente."
        else:
            idade = int(idade_str)
            if idade < 14 or idade > 99:
                erro = "A idade deve estar entre 14 e 99 anos."
            else:
                cadastros.append({
                    "nome": nome,
                    "email": email,
                    "idade": idade,
                    "curso": NOMES_CURSOS[curso_codigo]
                })
                return redirect(url_for("cadastro"))
            
    return render_template("cadastro.html", cadastros=cadastros, erro=erro)

if __name__ == "__main__":
    app.run(debug=True)