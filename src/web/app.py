from flask import Flask, render_template, request, redirect, url_for
from src.jeu.partie import Partie

app = Flask(__name__)
partie = Partie()

@app.route("/", methods=["GET", "POST"])
def accueil():
    if request.method == "POST":
        coup = request.form.get("coup", "")

        try:
            partie.jouer_coup(coup)
        except ValueError as erreur:
            print(erreur)

        return redirect(url_for("accueil"))
    
    plateau = partie.plateau()

    return render_template("index.html", plateau=plateau)

if __name__ == "__main__":
    app.run()