import pytest
from app import create_app
from app.models import equipment_database


@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True

    yield app

    # Reset database state after each test
    for equipment in equipment_database.values():
        equipment.borrowed_by = None
        equipment.due_date = None
        equipment.under_repair = False
        equipment.history = []


@pytest.fixture
def client(app):
    return app.test_client()
