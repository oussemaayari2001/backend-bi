# auth.py
from flask import Blueprint, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
import jwt
import datetime
from flasgger import swag_from

# Create blueprint
auth_bp = Blueprint("auth", __name__)

# These will be initialized later in app.py and injected
db = SQLAlchemy()
bcrypt = Bcrypt()

# ---------- Models ----------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False)

# ---------- Routes ----------
@auth_bp.route("/register", methods=["POST"])
@swag_from({
    'parameters': [
        {
            'in': 'body',
            'name': 'user',
            'required': True,
            'schema': {
                'properties': {
                    'name': {'type': 'string'},
                    'email': {'type': 'string'},
                    'password': {'type': 'string'},
                    'role': {'type': 'string'}
                }
            }
        }
    ],
    'responses': {200: {'description': 'User registered successfully'}}
})
def register():
    data = request.get_json()
    hashed_pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    new_user = User(
        name=data['name'],
        email=data['email'],
        password=hashed_pw,
        role=data['role']
    )
    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'message': 'User registered successfully'})
    except Exception:
        return jsonify({'error': 'Email already registered or DB error'}), 400


@auth_bp.route("/login", methods=["POST"])
@swag_from({
    'parameters': [
        {
            'in': 'body',
            'name': 'credentials',
            'required': True,
            'schema': {
                'properties': {
                    'email': {'type': 'string'},
                    'password': {'type': 'string'}
                }
            }
        }
    ],
    'responses': {200: {'description': 'Login successful with JWT token'}}
})
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()

    if user and bcrypt.check_password_hash(user.password, data['password']):
        token = jwt.encode({
            'user_id': user.id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=2)
        }, "your-secret-key", algorithm="HS256")

        return jsonify({
            "token": token,
            "role": user.role,
            "name": user.name
        })

    return jsonify({"error": "Invalid credentials"}), 401
