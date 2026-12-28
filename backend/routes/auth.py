from flask import Blueprint, request, session
import psycopg
from backend.services.banking import register_user,authenticate_user,BankingError
from backend.routes.decorators import login_required

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "A valid JSON object is required"}, 400

    required_fields = [
        "firstName",
        "lastName",
        "email",
        "password",
        "confirmPassword"
    ]

    for field in required_fields:
        if not isinstance(data.get(field), str) or not data[field].strip():
            return {"message": f"{field} is required"}, 400

    try:
        result = register_user(
            data["firstName"],
            data["lastName"],
            data["email"],
            data["password"],
            data["confirmPassword"]
        )

        return {
            "message": "Registration successful",
            "accountNumber": result["accountNumber"]
        }, 201

    except BankingError as error:
        return {"message": error.message}, error.status_code

    except psycopg.Error:
        return {"message": "Registration failed due to a database error"}, 500

    except Exception:
        return {"message": "An unexpected error occurred"}, 500
    
@auth_bp.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "A valid JSON object is required"}, 400

    email = data.get("email", "")
    password = data.get("password", "")

    if not isinstance(email, str) or not isinstance(password, str):
        return {"message": "Invalid input"}, 400

    try:
        user_id = authenticate_user(email, password)

        session.clear()
        session["user_id"] = user_id
        session.permanent = True

        return {"message": "Login successful"}, 200

    except BankingError as error:
        return {"message": error.message}, error.status_code

    except psycopg.Error:
        return {"message": "Login failed due to a server error"}, 500
    
@auth_bp.route("/api/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return {"message": "Logout successful"}, 200

