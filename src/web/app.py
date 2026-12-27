from flask import Flask, render_template, request, redirect, url_for, flash
from secrets import token_hex
from src.jeu.partie import Partie

app = Flask(__name__)
app.secret_key = token_hex(32)
partie = Partie()

@app.route("/", methods=["GET", "POST"])
def accueil():
    if request.method == "POST":
        coup = request.form.get("coup", "")

        try:
            partie.jouer_coup(coup)
        except ValueError as erreur:
            flash(str(erreur))

        return redirect(url_for("accueil"))
    
    plateau = partie.plateau()
    statut = partie.statut_partie()
    terminee = partie.terminee() # vérifie si la partie est terminée pour bloquer la saisie de coups

    return render_template("index.html", plateau=plateau, statut=statut, terminee=terminee)

@app.route("/abandonner", methods=["POST"])
def abandonner():
    partie.abandonner()
    return redirect(url_for("accueil"))


@app.route("/nouvelle_partie", methods=["POST"])
def nouvelle_partie():
    partie.nouvelle_partie()
    return redirect(url_for("accueil"))

if __name__ == "__main__":
    app.run()