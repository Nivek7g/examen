import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave_secreta_gestor_tareas_2024'
    DATABASE = os.environ.get('DATABASE_URL', 'tareas.db')