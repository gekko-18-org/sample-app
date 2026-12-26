import pytest
import json
from datetime import datetime, timedelta
from unittest.mock import patch
from app import create_app
from app.models import equipment_database, Equipment


@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True

    yield app

    for equipment in equipment_database.values():
        equipment.borrowed_by = None
        equipment.due_date = None


@pytest.fixture
def client(app):
    return app.test_client()


class TestEquipmentList:
    def test_list_equipment(self, client):
        response = client.get('/api/equipment')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 5
        assert data[0]['id'] == 'eq1'
        assert data[0]['name'] == 'プロジェクタ'
        assert data[0]['is_available'] is True

    def test_list_available_equipment(self, client):
        response = client.get('/api/equipment/available')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 5
        for equipment in data:
            assert equipment['is_available'] is True

    def test_list_borrowed_equipment(self, client):
        response = client.get('/api/equipment/borrowed')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 0

    def test_get_equipment(self, client):
        response = client.get('/api/equipment/eq1')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['id'] == 'eq1'
        assert data['name'] == 'プロジェクタ'
        assert data['is_available'] is True

    def test_get_nonexistent_equipment(self, client):
        response = client.get('/api/equipment/eq999')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data


class TestBorrowEquipment:
    def test_borrow_equipment(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['equipment']['borrowed_by'] == '田中太郎'
        assert data['equipment']['due_date'] == future_date
        assert data['equipment']['is_available'] is False

    def test_borrow_equipment_missing_fields(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={'borrowed_by': '田中太郎'}
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_borrow_equipment_invalid_date(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': '31-12-2026'
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'YYYY-MM-DD' in data['error']

    def test_borrow_already_borrowed_equipment(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '佐藤花子',
                'due_date': (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d')
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '既に貸し出されています' in data['error']

    def test_borrow_nonexistent_equipment(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq999/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )
        assert response.status_code == 404


class TestReturnEquipment:
    def test_return_equipment(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        response = client.post('/api/equipment/eq1/return')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['equipment']['borrowed_by'] is None
        assert data['equipment']['due_date'] is None
        assert data['equipment']['is_available'] is True
        assert '田中太郎' in data['message']

    def test_return_not_borrowed_equipment(self, client):
        response = client.post('/api/equipment/eq1/return')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '貸し出されていません' in data['error']

    def test_return_nonexistent_equipment(self, client):
        response = client.post('/api/equipment/eq999/return')
        assert response.status_code == 404

    def test_borrow_and_return_cycle(self, client):
        future_date = (datetime.now() + timedelta(days=8)).strftime('%Y-%m-%d')
        borrow_response = client.post(
            '/api/equipment/eq2/borrow',
            json={
                'borrowed_by': '佐藤花子',
                'due_date': future_date
            }
        )
        assert borrow_response.status_code == 201

        return_response = client.post('/api/equipment/eq2/return')
        assert return_response.status_code == 200

        future_date2 = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        borrow_again = client.post(
            '/api/equipment/eq2/borrow',
            json={
                'borrowed_by': '鈴木次郎',
                'due_date': future_date2
            }
        )
        assert borrow_again.status_code == 201
        data = json.loads(borrow_again.data)
        assert data['equipment']['borrowed_by'] == '鈴木次郎'


class TestBorrowedListUpdates:
    def test_borrowed_list_updates_after_borrow(self, client):
        client.get('/api/equipment/borrowed')

        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        response = client.get('/api/equipment/borrowed')
        data = json.loads(response.data)
        assert len(data) == 1
        assert data[0]['id'] == 'eq1'

    def test_available_list_updates_after_borrow(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        response = client.get('/api/equipment/available')
        data = json.loads(response.data)
        assert len(data) == 4
        equipment_ids = [eq['id'] for eq in data]
        assert 'eq1' not in equipment_ids


class TestBorrowValidation:
    def test_borrow_with_past_date(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': '2020-01-01'
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '今日以降' in data['error']

    def test_borrow_with_whitespace_only_borrowed_by(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '   ',
                'due_date': future_date
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '空白以外の文字' in data['error']

    def test_borrow_with_empty_borrowed_by(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '',
                'due_date': future_date
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '空白以外の文字' in data['error']

    def test_borrow_with_integer_borrowed_by(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': 123,
                'due_date': future_date
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '文字列' in data['error']

    def test_borrow_with_integer_due_date(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': 20261231
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '文字列' in data['error']

    def test_borrow_with_list_body(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json=['田中太郎', '2026-12-31']
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'JSON オブジェクト' in data['error']

    def test_borrow_with_malformed_json(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            data='{invalid json}',
            content_type='application/json'
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'JSON オブジェクト' in data['error']

    def test_borrow_with_today_date(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': datetime.now().strftime('%Y-%m-%d')
            }
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['equipment']['borrowed_by'] == '田中太郎'

    def test_borrow_with_future_date(self, client):
        future_date = (datetime.now() + timedelta(days=100)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['equipment']['due_date'] == future_date

    def test_borrow_with_valid_borrowed_by_name(self, client):
        future_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['equipment']['borrowed_by'] == '田中太郎'

    def test_borrow_with_malformed_date_format_no_leading_zero_month(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': '2027-1-05'
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'YYYY-MM-DD' in data['error']

    def test_borrow_with_malformed_date_format_no_leading_zero_day(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': '2027-01-5'
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'YYYY-MM-DD' in data['error']

    def test_borrow_with_malformed_date_format_no_leading_zeros(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': '2027-1-5'
            }
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'YYYY-MM-DD' in data['error']


class TestOverdueEquipment:
    def test_list_overdue_equipment_with_future_date(self, client):
        future_date = (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        response = client.get('/api/equipment/overdue')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 0

    def test_list_overdue_equipment_empty(self, client):
        response = client.get('/api/equipment/overdue')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 0
        assert isinstance(data, list)


class TestExtendDueDate:
    def test_extend_due_date_success(self, client):
        future_date = (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        new_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/extend-due-date',
            json={'new_due_date': new_date}
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['equipment']['due_date'] == new_date
        assert data['equipment']['is_overdue'] is False
        assert data['previous_due_date'] == future_date

    def test_extend_due_date_not_borrowed(self, client):
        new_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/extend-due-date',
            json={'new_due_date': new_date}
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '貸し出されていません' in data['error']

    def test_extend_due_date_nonexistent_equipment(self, client):
        new_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq999/extend-due-date',
            json={'new_due_date': new_date}
        )
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_extend_due_date_with_past_date(self, client):
        future_date = (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        past_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/extend-due-date',
            json={'new_due_date': past_date}
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '今日以降' in data['error']

    def test_extend_due_date_with_invalid_format(self, client):
        future_date = (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        response = client.post(
            '/api/equipment/eq1/extend-due-date',
            json={'new_due_date': '31-12-2026'}
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'YYYY-MM-DD' in data['error']

    def test_extend_due_date_missing_field(self, client):
        future_date = (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        response = client.post(
            '/api/equipment/eq1/extend-due-date',
            json={}
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert '新しい返却期限を指定してください' in data['error']

    def test_extend_due_date_multiple_times(self, client):
        future_date = (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={
                'borrowed_by': '田中太郎',
                'due_date': future_date
            }
        )

        new_date_1 = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response1 = client.post(
            '/api/equipment/eq1/extend-due-date',
            json={'new_due_date': new_date_1}
        )
        assert response1.status_code == 200
        data1 = json.loads(response1.data)
        assert data1['equipment']['due_date'] == new_date_1
        assert data1['previous_due_date'] == future_date

        new_date_2 = (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d')
        response2 = client.post(
            '/api/equipment/eq1/extend-due-date',
            json={'new_due_date': new_date_2}
        )
        assert response2.status_code == 200
        data2 = json.loads(response2.data)
        assert data2['equipment']['due_date'] == new_date_2
        assert data2['previous_due_date'] == new_date_1
