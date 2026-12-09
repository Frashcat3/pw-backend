from flask import Flask, render_template, request, redirect, url_for
import database as db

app = Flask(__name__)

@app.route("/")
def index():
    termo = request.args.get("q", "").strip()

    if termo:
        games = db.pesquisar(termo)
    else:
        games = db.listar_todos()

    return render_template("index.html", games=games, termo=termo)

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form["nome"].strip()
        genero = request.form["genero"].strip()
        plataforma = request.form["plataforma"].strip()
        nota = float(request.form["nota"])

        if nome and genero and plataforma:
            db.inserir(nome, genero, plataforma, nota)
            return redirect(url_for("index.html"))
    return render_template("cadastro.html")

if __name__ == "__main__":
    app.run(debug=True)