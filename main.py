"""Encargo 3 - Programación Web: aplicación Flask con dos ejercicios."""

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

NOTA_MINIMA, NOTA_MAXIMA, NOTA_APROBACION = 10, 70, 40
ASISTENCIA_MINIMA = 75

# Registros en memoria: se borran al detener el servidor.
historial_notas = []


def leer_entero(campo, etiqueta, minimo, maximo):
    """Lee un campo del formulario y valida que sea un entero en el rango."""
    try:
        valor = int(request.form.get(campo, ""))
    except ValueError:
        raise ValueError(f"{etiqueta} debe ser un número entero.") from None
    if not minimo <= valor <= maximo:
        raise ValueError(f"{etiqueta} debe estar entre {minimo} y {maximo}.")
    return valor


def evaluar(notas, asistencia):
    """Devuelve el promedio y el estado del estudiante."""
    promedio = sum(notas) / len(notas)
    aprueba = promedio >= NOTA_APROBACION and asistencia >= ASISTENCIA_MINIMA
    return round(promedio, 1), "APROBADO" if aprueba else "REPROBADO"


def contar_letras(nombre):
    """Cuenta solo letras (ignora espacios, guiones y números)."""
    return sum(caracter.isalpha() for caracter in nombre)


def nombres_mas_largos(nombres):
    """Devuelve los nombres con más letras (puede haber empate) y su largo."""
    largo = max(contar_letras(nombre) for nombre in nombres)
    return [n for n in nombres if contar_letras(n) == largo], largo


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ejercicio/<int:numero>")
def ir_a_ejercicio(numero):
    """Ruta con parámetro: redirige al ejercicio o aborta con 404."""
    if numero not in (1, 2):
        abort(404)
    return redirect(url_for(f"ejercicio{numero}"))


@app.route("/ejercicio1", methods=["GET", "POST"])
def ejercicio1():
    resultado = error = None
    if request.method == "POST":
        try:
            notas = [
                leer_entero(f"nota{i}", f"La nota {i}", NOTA_MINIMA, NOTA_MAXIMA)
                for i in range(1, 4)
            ]
            asistencia = leer_entero("asistencia", "La asistencia", 0, 100)
        except ValueError as excepcion:
            error = str(excepcion)
        else:
            promedio, estado = evaluar(notas, asistencia)
            resultado = {"promedio": promedio, "estado": estado}
            historial_notas.append(
                {"notas": notas, "asistencia": asistencia, **resultado}
            )
    return render_template(
        "ejercicio1.html",
        resultado=resultado,
        error=error,
        historial=historial_notas,
    )


@app.route("/ejercicio1/limpiar", methods=["POST"])
def limpiar_historial():
    historial_notas.clear()
    return redirect(url_for("ejercicio1"))


@app.route("/ejercicio2", methods=["GET", "POST"])
def ejercicio2():
    resultado = error = None
    if request.method == "POST":
        nombres = [request.form.get(f"nombre{i}", "").strip() for i in range(1, 4)]
        if not all(contar_letras(nombre) for nombre in nombres):
            error = "Ingresa los 3 nombres usando letras."
        elif len({nombre.casefold() for nombre in nombres}) < 3:
            error = "Los 3 nombres deben ser diferentes."
        else:
            ganadores, largo = nombres_mas_largos(nombres)
            resultado = {"nombres": ganadores, "largo": largo}
    return render_template("ejercicio2.html", resultado=resultado, error=error)


@app.errorhandler(404)
def no_encontrado(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
