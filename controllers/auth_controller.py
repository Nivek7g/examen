from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.database import get_db_connection
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3

bp = Blueprint('auth_controller', __name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Inicio de sesión exitoso.')
            return redirect(url_for('tareas_controller.index'))
        else:
            flash('Credenciales incorrectas.')
    
    return render_template('auth/login.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash('Las contraseñas no coinciden.')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres.')
            return render_template('auth/register.html')

        conn = get_db_connection()
        try:
            hashed = generate_password_hash(password)
            conn.execute('''
            INSERT INTO users (username, password_hash)
            VALUES (?, ?)
            ''', (username, hashed))
            conn.commit()
            flash('Usuario registrado correctamente. Ahora puedes iniciar sesión.')
            return redirect(url_for('auth_controller.login'))
        except sqlite3.IntegrityError:
            flash('El nombre de usuario ya existe.')
        finally:
            conn.close()

    return render_template('auth/register.html')

@bp.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada.')
    return redirect(url_for('auth_controller.login'))