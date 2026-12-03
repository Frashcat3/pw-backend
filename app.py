from flask import Flask
app = Flask(__name__)
@app.route("/")
def inicio():
    return "<h1>Olá mundo!</h1><p>Meu primeiro site com Flask</p>"
if __name__ == "__main__":
    app.run(debug=True)