from flask import Flask, render_template, request, redirect, url_for, flash
import redis, json, uuid, os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "secret_key"

r = redis.Redis(
    host=os.getenv("KEYDB_HOST"),
    port=int(os.getenv("KEYDB_PORT")),
    password=os.getenv("KEYDB_PASSWORD"),
    decode_responses=True
)

@app.route("/")
def index():
    libros = []
    for key in r.scan_iter("libro:*"):
        libros.append(json.loads(r.get(key)))
    return render_template("index.html", libros=libros)

@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        data = {
            "id": str(uuid.uuid4()),
            "titulo": request.form["titulo"],
            "autor": request.form["autor"],
            "genero": request.form["genero"],
            "estado": request.form["estado"]
        }
        r.set(f"libro:{data['id']}", json.dumps(data))
        flash("Libro agregado correctamente", "success")
        return redirect(url_for("index"))
    return render_template("agregar.html")

@app.route("/editar/<id>", methods=["GET", "POST"])
def editar(id):
    key = f"libro:{id}"
    libro_raw = r.get(key)
    if not libro_raw:
        flash("Libro no encontrado", "danger")
        return redirect(url_for("index"))
    libro = json.loads(libro_raw)

    if request.method == "POST":
        libro["titulo"] = request.form["titulo"]
        libro["autor"] = request.form["autor"]
        libro["genero"] = request.form["genero"]
        libro["estado"] = request.form["estado"]
        r.set(key, json.dumps(libro))
        flash("Libro actualizado", "success")
        return redirect(url_for("index"))

    return render_template("editar.html", libro=libro)

@app.route("/eliminar/<id>")
def eliminar(id):
    key = f"libro:{id}"
    if r.delete(key):
        flash("Libro eliminado", "success")
    else:
        flash("Libro no encontrado", "danger")
    return redirect(url_for("index"))

@app.route("/buscar", methods=["POST"])
def buscar():
    termino = request.form["termino"].lower()
    resultados = []
    for key in r.scan_iter("libro:*"):
        libro = json.loads(r.get(key))
        if termino in libro["titulo"].lower() or termino in libro["autor"].lower() or termino in libro["genero"].lower():
            resultados.append(libro)
    return render_template("index.html", libros=resultados)

if __name__ == "__main__":
    app.run(debug=True)
