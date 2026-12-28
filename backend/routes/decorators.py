from functools import wraps
from flask import session, g
from backend.database.connection import get_db_connection
from backend.models.user import get_user_role
import psycopg

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return {"message": "Authentication required"}, 401

        return function(*args, **kwargs)

    return wrapper

def admin_required(function):
    @wraps(function)
    def wrapper(*args,**kwargs):
        user_id = session.get("user_id")
        if user_id is None:
            return {"message":"Authentication required"},401
        
        try :
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    role = get_user_role(cursor, user_id)
            if role != "admin":
                return {"message": "Administrator access required"}, 403

            g.admin_user_id = user_id

        except psycopg.Error:
            return {"message": "Unable to verify administrator access"}, 500
        
        return function(*args, **kwargs)
    return wrapper