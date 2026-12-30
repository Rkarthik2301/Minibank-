from backend.app import app as flask_app
from backend.database.connection import get_db_connection
import pytest

TEST_DATABASE = "minibank_test"

@pytest.fixture
def app():
    flask_app.config.update(
        TESTING=True,
        DB_NAME=TEST_DATABASE,
        SECRET_KEY="pytest-test-secret"
    )
    assert flask_app.config["DB_NAME"] == TEST_DATABASE
    yield flask_app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture(autouse=True)
def clean_database(app):
    assert app.config["DB_NAME"] == TEST_DATABASE

    with app.app_context():
        with get_db_connection() as connection:
            connection.execute("""
                TRUNCATE TABLE
                    minibank.transactions,
                    minibank.accounts,
                    minibank.users
                RESTART IDENTITY CASCADE
            """)

    yield
    
    with app.app_context():
        with get_db_connection() as connection:
            connection.execute("""
                TRUNCATE TABLE
                    minibank.transactions,
                    minibank.accounts,
                    minibank.users
                RESTART IDENTITY CASCADE
            """)
            
@pytest.fixture
def db_connection(app):
    with app.app_context():
        with get_db_connection() as connection:
            yield connection