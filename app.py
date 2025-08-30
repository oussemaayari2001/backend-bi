# app.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from flasgger import Swagger
import pymysql

print("Initializing Flask app...")
app = Flask(__name__)
CORS(app)

# ---------- Database Config ----------
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/authdb'
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print("Initializing SQLAlchemy, Bcrypt, and Swagger...")
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
swagger = Swagger(app)

# ---------- Create DB if not exists ----------
def create_database_if_not_exists():
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='',
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute("CREATE DATABASE IF NOT EXISTS authdb")
    finally:
        connection.close()

create_database_if_not_exists()

print("Importing auth_bp...")
from auth import auth_bp, db as auth_db, bcrypt as auth_bcrypt

# Inject initialized instances into auth.py
auth_db.Model = db.Model
auth_db.session = db.session
auth_bcrypt.generate_password_hash = bcrypt.generate_password_hash
auth_bcrypt.check_password_hash = bcrypt.check_password_hash

print("Registering auth blueprint...")
app.register_blueprint(auth_bp, url_prefix="/auth")

print("Creating tables...")
with app.app_context():
    db.create_all()

print("Running the app...")
if __name__ == "__main__":
    app.run(debug=True, port=5000)
