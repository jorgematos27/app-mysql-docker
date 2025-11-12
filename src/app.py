from flask import Flask
import mysql.connector
import os
import time

app = Flask(__name__)

# Configuración de la base de datos
db_config = {
    'host': os.getenv('DB_HOST', 'mysql'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'password'),
    'database': os.getenv('DB_NAME', 'testdb')
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except mysql.connector.Error as err:
        print(f"Error de conexión: {err}")
        return None

def wait_for_db(max_retries=30, delay=2):
    """Esperar a que la base de datos esté disponible"""
    for i in range(max_retries):
        conn = get_db_connection()
        if conn:
            conn.close()
            print("✅ Conectado a la base de datos!")
            return True
        print(f"⏳ Esperando a la base de datos... ({i+1}/{max_retries})")
        time.sleep(delay)
    print("❌ No se pudo conectar a la base de datos")
    return False

@app.route('/')
def hello_world():
    # Intentar conectar a la base de datos
    conn = get_db_connection()
    
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT message FROM messages ORDER BY id LIMIT 1")
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            if result:
                return f'<h1>{result[0]}</h1><p>✅ Conexión a MySQL exitosa!</p>'
            else:
                return '<h1>Hola Mundo!</h1><p>✅ Conectado a MySQL pero no hay mensajes</p>'
        except Exception as e:
            return f'<h1>Hola Mundo!</h1><p>⚠️ Conectado pero error en consulta: {str(e)}</p>'
    else:
        return '<h1>Hola Mundo!</h1><p>❌ Error al conectar con la base de datos</p>'

@app.route('/health')
def health():
    conn = get_db_connection()
    if conn:
        conn.close()
        return 'OK - Database connected'
    else:
        return 'ERROR - Database connection failed'

if __name__ == '__main__':
    print("🚀 Iniciando aplicación Flask...")
    wait_for_db()
    app.run(host='0.0.0.0', port=5000, debug=True)