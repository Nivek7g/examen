from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.database import get_db_connection
from utils.helpers import login_required

bp = Blueprint('tareas_controller', __name__)

@bp.route('/')
@login_required
def index():
    conn = get_db_connection()
    tareas = conn.execute(
        'SELECT * FROM tasks WHERE user_id = ? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    return render_template('tareas/list.html', tareas=tareas)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        
        if not title:
            flash('El título es obligatorio.')
            return render_template('tareas/add.html')
        
        conn = get_db_connection()
        conn.execute(
            'INSERT INTO tasks (title, description, user_id) VALUES (?, ?, ?)',
            (title, description, session['user_id'])
        )
        conn.commit()
        conn.close()
        
        flash('Tarea agregada correctamente.')
        return redirect(url_for('tareas_controller.index'))
    
    return render_template('tareas/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    conn = get_db_connection()
    tarea = conn.execute(
        'SELECT * FROM tasks WHERE id = ? AND user_id = ?', 
        (id, session['user_id'])
    ).fetchone()

    if not tarea:
        conn.close()
        flash('Tarea no encontrada.')
        return redirect(url_for('tareas_controller.index'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']

        conn.execute(
            'UPDATE tasks SET title = ?, description = ? WHERE id = ? AND user_id = ?',
            (title, description, id, session['user_id'])
        )
        conn.commit()
        conn.close()

        flash('Tarea actualizada correctamente.')
        return redirect(url_for('tareas_controller.index'))

    conn.close()
    return render_template('tareas/edit.html', tarea=tarea)

@bp.route('/delete/<int:id>')
@login_required
def delete(id):
    conn = get_db_connection()
    conn.execute(
        'DELETE FROM tasks WHERE id = ? AND user_id = ?', 
        (id, session['user_id'])
    )
    conn.commit()
    conn.close()

    flash('Tarea eliminada correctamente.')
    return redirect(url_for('tareas_controller.index'))

@bp.route('/toggle/<int:id>')
@login_required
def toggle_completed(id):
    conn = get_db_connection()
    tarea = conn.execute(
        'SELECT * FROM tasks WHERE id = ? AND user_id = ?', 
        (id, session['user_id'])
    ).fetchone()
    
    if tarea:
        new_status = not tarea['completed']
        conn.execute(
            'UPDATE tasks SET completed = ? WHERE id = ?', 
            (new_status, id)
        )
        conn.commit()
        status_text = "completada" if new_status else "pendiente"
        flash(f'Tarea marcada como {status_text}.')
    
    conn.close()
    return redirect(url_for('tareas_controller.index'))