from flask import Flask, render_template, request, redirect, url_for
from models import Criterio, Escala, Formula, Cuestionario, GestorCuestionarios
import webbrowser, threading,socket

app = Flask(__name__)
gestor = GestorCuestionarios()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/docente/criterios', methods=['GET', 'POST'])
def criterios():
    if request.method == 'POST':
        criterios_texto = request.form.getlist('criterios')
        cuestionario = Cuestionario()
        for t in criterios_texto:
            if t.strip():
                cuestionario.add_criterio(Criterio(t))
        gestor.guardar(cuestionario)
        return redirect(url_for('escala', quiz_id=cuestionario.id))
    return render_template('crear_criterios.html')

@app.route('/docente/escala/<quiz_id>', methods=['GET', 'POST'])
def escala(quiz_id):
    cuestionario = gestor.cargar(quiz_id)
    if request.method == 'POST':
        opciones = {}
        # Obtener los datos del formulario que tienen nombres genéricos
        # y reconstruir el diccionario de opciones.
        for key in request.form:
            if key.startswith('opcion_texto_'):
                # Extraer el índice del campo, por ejemplo, de 'opcion_texto_1'
                indice = key.split('_')[-1]
                
                # Obtener el texto de la opción
                texto = request.form[key]
                
                # Obtener el valor de la opción, usando el mismo índice
                valor_key = f'opcion_valor_{indice}'
                if valor_key in request.form:
                    try:
                        valor = int(request.form[valor_key])
                        opciones[texto] = valor
                    except (ValueError, TypeError):
                        # Manejo de error si el valor no es un número
                        # Podrías agregar un mensaje flash o redirigir con un error
                        print(f"Error: El valor para '{texto}' no es un número válido.")
                        return redirect(url_for('escala', quiz_id=quiz_id))
        
        # Crear el objeto Escala con el nuevo diccionario de opciones
        escala = Escala(opciones)
        cuestionario.escala = escala
        gestor.guardar(cuestionario)
        return redirect(url_for('formula', quiz_id=quiz_id))
    
    return render_template('crear_escala.html', cuestionario=cuestionario)

@app.route('/docente/formula/<quiz_id>', methods=['GET', 'POST'])
def formula(quiz_id):
    cuestionario = gestor.cargar(quiz_id)
    if request.method == 'POST':
        tipo = request.form['tipo']
        cuestionario.formula = Formula(tipo)
        gestor.guardar(cuestionario)
        return redirect(url_for('preview', quiz_id=quiz_id))
    return render_template('crear_formula.html', cuestionario=cuestionario)

@app.route('/docente/preview/<quiz_id>')
def preview(quiz_id):
    cuestionario = gestor.cargar(quiz_id)
    return render_template('preview.html', cuestionario=cuestionario)

@app.route('/estudiante/<quiz_id>', methods=['GET', 'POST'])
def estudiante(quiz_id):
    cuestionario = gestor.cargar(quiz_id)
    if request.method == 'POST':
        respuestas = {crit.texto: int(request.form[crit.texto]) for crit in cuestionario.criterios}
        puntaje = cuestionario.calcular_puntaje(respuestas)

        # 1. Calcular el puntaje máximo de la escala.
        max_escala = max(cuestionario.escala.opciones.values())
        
        # 2. Obtener el número de criterios.
        num_criterios = len(cuestionario.criterios)
        
        # 3. Calcular el puntaje máximo total.
        puntaje_maximo = max_escala * num_criterios
        return render_template('resultado.html', puntaje=puntaje, respuestas=respuestas, puntaje_maximo=puntaje_maximo)
    return render_template('estudiante.html', cuestionario=cuestionario)

def obtener_ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # No importa si no hay internet, no se llega a conectar
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

if __name__ == "__main__":
    local_ip = obtener_ip_local()
    port = 5000

    print(f"Servidor corriendo en: http://{local_ip}:{port}")
    print("Abrilo en tu PC o en otro dispositivo conectado a la misma red.")

    # Abrir navegador en la IP correcta
    threading.Timer(1, lambda: webbrowser.open(f"http://{local_ip}:{port}")).start()

    # Escuchar en todas las interfaces
    app.run(host="0.0.0.0", port=port, debug=True)


