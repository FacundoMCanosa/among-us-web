# app.py

import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'among_us_secret_key'

# --- SECCIÓN DE BASE DE DATOS (SIN CAMBIOS) ---
def get_db_connection():
    conn = sqlite3.connect('among_us_db.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS partidas (
            codigo_sala TEXT PRIMARY KEY,
            nombre_host TEXT NOT NULL,
            reglas TEXT,
            jugadores_actuales INTEGER NOT NULL,
            max_jugadores INTEGER NOT NULL DEFAULT 10,
            modo_juego TEXT,
            region TEXT,
            estado TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# --- NUEVAS RUTAS PARA SERVIR LAS PÁGINAS ESTÁTICAS ---

@app.route('/')
def home():
    # Esta ruta ahora sirve tu página de inicio original
    return render_template('home.html')

@app.route('/roles')
def roles():
    return render_template('roles.html')

@app.route('/formulario')
def formulario():
    return render_template('formulario.html')

# --- RUTAS DE LA APLICACIÓN DE PARTIDAS (MODIFICADAS) ---

# Ruta principal para mostrar todas las partidas (Read)
# Se renombra la función y la ruta para evitar conflictos
@app.route('/partidas')
def listar_partidas():
    conn = get_db_connection()
    partidas = conn.execute('SELECT * FROM partidas').fetchall()
    conn.close()
    # Apunta al nuevo nombre del archivo: partidas.html
    return render_template('partidas.html', partidas=partidas)

# Ruta para agregar una nueva partida (Create)
@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    if request.method == 'POST':
        # ... (lógica sin cambios)
        codigo_sala = request.form['codigo_sala']
        nombre_host = request.form['nombre_host']
        reglas = request.form['reglas']
        jugadores_actuales = request.form['jugadores_actuales']
        max_jugadores = request.form['max_jugadores']
        modo_juego = request.form['modo_juego']
        region = request.form['region']
        estado = request.form['estado']

        if not codigo_sala or not nombre_host or not jugadores_actuales or not max_jugadores or not estado:
            flash('Código, Host, Jugadores, Máx. Jugadores y Estado son campos requeridos.', 'danger')
            return redirect(url_for('agregar'))
        
        if len(codigo_sala) != 6:
            flash('El código de la sala debe tener 6 caracteres.', 'danger')
            return redirect(url_for('agregar'))

        conn = get_db_connection()
        try:
            conn.execute('''
                INSERT INTO partidas (codigo_sala, nombre_host, reglas, jugadores_actuales, max_jugadores, modo_juego, region, estado) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (codigo_sala.upper(), nombre_host, reglas, int(jugadores_actuales), int(max_jugadores), modo_juego, region, estado)
            )
            conn.commit()
            flash(f'¡Partida {codigo_sala.upper()} creada exitosamente!', 'success')
        except sqlite3.IntegrityError:
            flash(f'Error: El código de sala "{codigo_sala.upper()}" ya existe.', 'danger')
        finally:
            conn.close()
        
        # CORRECCIÓN: Redirigir a la nueva función de la lista de partidas
        return redirect(url_for('listar_partidas'))

    return render_template('agregar.html')

# Ruta para editar una partida (Update)
@app.route('/editar/<string:codigo_sala>', methods=['GET', 'POST'])
def editar(codigo_sala):
    conn = get_db_connection()
    partida = conn.execute('SELECT * FROM partidas WHERE codigo_sala = ?', (codigo_sala,)).fetchone()

    if request.method == 'POST':
        # ... (lógica sin cambios)
        nombre_host = request.form['nombre_host']
        reglas = request.form['reglas']
        jugadores_actuales = request.form['jugadores_actuales']
        max_jugadores = request.form['max_jugadores']
        modo_juego = request.form['modo_juego']
        region = request.form['region']
        estado = request.form['estado']

        if not nombre_host or not jugadores_actuales or not max_jugadores or not estado:
            flash('Host, Jugadores, Máx. Jugadores y Estado son campos requeridos.', 'danger')
            return redirect(url_for('editar', codigo_sala=codigo_sala))

        conn.execute('''UPDATE partidas SET 
                        nombre_host = ?, reglas = ?, jugadores_actuales = ?, max_jugadores = ?, 
                        modo_juego = ?, region = ?, estado = ?
                        WHERE codigo_sala = ?''',
                     (nombre_host, reglas, int(jugadores_actuales), int(max_jugadores), modo_juego, region, estado, codigo_sala))
        conn.commit()
        conn.close()
        flash(f'¡Partida {codigo_sala} actualizada exitosamente!', 'success')
        
        # CORRECCIÓN: Redirigir a la nueva función de la lista de partidas
        return redirect(url_for('listar_partidas'))

    conn.close()
    return render_template('editar.html', partida=partida)

# Ruta para eliminar una partida (Delete)
@app.route('/eliminar/<string:codigo_sala>')
def eliminar(codigo_sala):
    conn = get_db_connection()
    conn.execute('DELETE FROM partidas WHERE codigo_sala = ?', (codigo_sala,))
    conn.commit()
    conn.close()
    flash(f'¡Partida {codigo_sala} eliminada exitosamente!', 'warning')
    # CORRECCIÓN: Redirigir a la nueva función de la lista de partidas
    return redirect(url_for('listar_partidas'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)