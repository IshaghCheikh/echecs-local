from flask import Flask, render_template, request, redirect, url_for, flash
from secrets import token_hex
from werkzeug.wrappers import Response
from src.jeu.partie import Partie

app = Flask(__name__)
app.secret_key = token_hex(32)
partie = Partie()
NIVEAUX = ["Débutant", "Facile", "Moyen", "Difficile"]

@app.route("/", methods=["GET", "POST"])
def accueil() -> str | Response:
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

    # Surlignage du dernier coup du bot
    depart = None
    arrivee = None

    if partie.board.move_stack:
        dernier_coup = partie.board.peek()
        depart = dernier_coup.from_square
        arrivee = dernier_coup.to_square

    return render_template("index.html", plateau=plateau, statut=statut, terminee=terminee, depart=depart, arrivee=arrivee, niveaux=NIVEAUX, niveau=NIVEAUX[partie.profondeur])

@app.route("/abandonner", methods=["POST"])
def abandonner() -> Response:
    partie.abandonner()
    return redirect(url_for("accueil"))


@app.route("/nouvelle_partie", methods=["POST"])
def nouvelle_partie() -> Response:
    nom = request.form.get("niveau", NIVEAUX[partie.profondeur])

    if nom in NIVEAUX:
        partie.nouvelle_partie(NIVEAUX.index(nom))
    else:
        flash("Niveau invalide.")

    return redirect(url_for("accueil"))

if __name__ == "__main__":
    app.run()