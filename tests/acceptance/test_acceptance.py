"""Acceptance tests for equipment management API."""
import pytest
import json
from datetime import datetime, timedelta
from unittest.mock import patch


class TestEquipmentListAcceptance:
    """Test: 備品一覧を GET /api/equipment で取得"""

    def test_備品一覧を取得__200で配列が返る(self, client):
        response = client.get('/api/equipment')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) > 0


class TestAvailableEquipmentAcceptance:
    """Test: 利用可能な備品のみを GET /api/equipment/available で取得"""

    def test_利用可能な備品を取得_1つ貸し出してから__空いているもだけが返る(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq4/borrow',
            json={'borrowed_by': 'PreBorrow', 'due_date': tomorrow}
        )
        response = client.get('/api/equipment/available')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 4
        eq_ids = [item['id'] for item in data]
        assert 'eq4' not in eq_ids
        for item in data:
            assert item.get('is_available') is True


class TestBorrowWithValidDateAcceptance:
    """Test: 貸し出す（有効な日付）"""

    def test_有効な日付で貸し出す__201で返却情報が返る(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={'borrowed_by': 'Alice', 'due_date': tomorrow}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['equipment']['is_available'] is False
        assert data['equipment']['borrowed_by'] == 'Alice'


class TestBorrowWithPastDateAcceptance:
    """Test: 貸し出す（過去の日付）"""

    def test_過去の日付で貸し出す__400で拒否される(self, client):
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/borrow',
            json={'borrowed_by': 'Bob', 'due_date': yesterday}
        )
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data


class TestBorrowAlreadyBorrowedAcceptance:
    """Test: 貸し出す（既に貸し出し中）"""

    def test_貸し出し中の備品を貸し出す__400で拒否される(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq2/borrow',
            json={'borrowed_by': 'Charlie', 'due_date': tomorrow}
        )
        response = client.post(
            '/api/equipment/eq2/borrow',
            json={'borrowed_by': 'David', 'due_date': tomorrow}
        )
        assert response.status_code == 400
        data = response.get_json()
        assert 'この備品は既に貸し出されています' in data['error']


class TestReturnBorrowedEquipmentAcceptance:
    """Test: 返却する（貸し出し中の備品）"""

    def test_貸し出し中の備品を返却__200で空きになる(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq3/borrow',
            json={'borrowed_by': 'Eve', 'due_date': tomorrow}
        )
        response = client.post('/api/equipment/eq3/return')
        assert response.status_code == 200
        data = response.get_json()
        assert data['equipment']['is_available'] is True
        assert data['equipment']['borrowed_by'] is None


class TestReturnNotBorrowedEquipmentAcceptance:
    """Test: 返却する（貸し出してない備品）"""

    def test_貸し出していない備品を返却__400で拒否される(self, client):
        response = client.post('/api/equipment/eq1/return')
        assert response.status_code == 400
        data = response.get_json()
        assert 'この備品は貸し出されていません' in data['error']


class TestNonexistentEquipmentAcceptance:
    """Test: 存在しない備品にアクセス"""

    def test_存在しない備品にアクセス__404が返る(self, client):
        response = client.get('/api/equipment/nonexistent')
        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data


class TestInvalidJsonAcceptance:
    """Test: 無効な JSON をリクエスト"""

    def test_無効なJSONをリクエスト__400で拒否される(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            data='invalid json',
            content_type='application/json'
        )
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data


class TestOverdueEquipmentAcceptance:
    """Test: 返却期限を過ぎた備品の一覧を GET /api/equipment/overdue で取得"""

    def test_返却期限を過ぎた備品を取得_空のリストが返る(self, client):
        response = client.get('/api/equipment/overdue')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 0


class TestExtendDueDateAcceptance:
    """Test: 返却期限を延長する"""

    def test_返却期限を延長_貸し出し中の備品を延長__200で延長情報が返る(self, client):
        future_date = (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq3/borrow',
            json={'borrowed_by': 'ExtendUser', 'due_date': future_date}
        )
        new_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq3/extend-due-date',
            json={'new_due_date': new_date}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['equipment']['due_date'] == new_date
        assert data['equipment']['is_overdue'] is False
        assert data['previous_due_date'] == future_date

    def test_返却期限を延長_貸し出してない備品を延長__400で拒否される(self, client):
        new_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        response = client.post(
            '/api/equipment/eq1/extend-due-date',
            json={'new_due_date': new_date}
        )
        assert response.status_code == 400
        data = response.get_json()
        assert 'この備品は貸し出されていません' in data['error']


class TestEquipmentHistoryAcceptance:
    """Test: 備品の貸し出し履歴を GET /api/equipment/<id>/history で取得"""

    def test_履歴がない備品を取得__空のリストが返る(self, client):
        response = client.get('/api/equipment/eq1/history')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 0

    def test_貸し出しから返却まで__イベントが記録される(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq2/borrow',
            json={'borrowed_by': 'Alice', 'due_date': tomorrow}
        )
        client.post('/api/equipment/eq2/return')

        response = client.get('/api/equipment/eq2/history')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        assert data[0]['event_type'] == 'borrowed'
        assert data[0]['borrowed_by'] == 'Alice'
        assert data[0]['due_date'] == tomorrow
        assert data[1]['event_type'] == 'returned'
        assert data[1]['returned_by'] == 'Alice'

    def test_返却期限延長__イベントが記録される(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        new_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq3/borrow',
            json={'borrowed_by': 'Bob', 'due_date': tomorrow}
        )
        client.post(
            '/api/equipment/eq3/extend-due-date',
            json={'new_due_date': new_date}
        )

        response = client.get('/api/equipment/eq3/history')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        assert data[0]['event_type'] == 'borrowed'
        assert data[1]['event_type'] == 'extended'
        assert data[1]['new_due_date'] == new_date
        assert data[1]['previous_due_date'] == tomorrow

    def test_複数回の貸し出し__全イベントが時系列で記録される(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        next_week = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq4/borrow',
            json={'borrowed_by': 'Charlie', 'due_date': tomorrow}
        )
        client.post('/api/equipment/eq4/return')
        client.post(
            '/api/equipment/eq4/borrow',
            json={'borrowed_by': 'David', 'due_date': next_week}
        )

        response = client.get('/api/equipment/eq4/history')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 3
        assert data[0]['event_type'] == 'borrowed'
        assert data[0]['borrowed_by'] == 'Charlie'
        assert data[1]['event_type'] == 'returned'
        assert data[1]['returned_by'] == 'Charlie'
        assert data[2]['event_type'] == 'borrowed'
        assert data[2]['borrowed_by'] == 'David'

    def test_存在しない備品の履歴を取得__404が返る(self, client):
        response = client.get('/api/equipment/nonexistent/history')
        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data


class TestDueSoonEquipmentAcceptance:
    """Test: 返却期限が7日以内の備品を GET /api/equipment/due-soon で取得"""

    def test_返却期限が7日以内の備品を取得_複数貸し出してから_7日以内のもだけが返る(self, client):
        today = datetime.now()
        due_in_1_day = (today + timedelta(days=1)).strftime('%Y-%m-%d')
        due_in_7_days = (today + timedelta(days=7)).strftime('%Y-%m-%d')
        due_in_8_days = (today + timedelta(days=8)).strftime('%Y-%m-%d')

        client.post(
            '/api/equipment/eq1/borrow',
            json={'borrowed_by': 'Alice', 'due_date': due_in_1_day}
        )
        client.post(
            '/api/equipment/eq2/borrow',
            json={'borrowed_by': 'Bob', 'due_date': due_in_7_days}
        )
        client.post(
            '/api/equipment/eq3/borrow',
            json={'borrowed_by': 'Charlie', 'due_date': due_in_8_days}
        )

        response = client.get('/api/equipment/due-soon')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 2
        eq_ids = [item['id'] for item in data]
        assert 'eq1' in eq_ids
        assert 'eq2' in eq_ids
        assert 'eq3' not in eq_ids


class TestBorrowerEquipmentAcceptance:
    """Test: ある人が借りている備品を GET /api/equipment/borrowed-by/<borrower_name> で取得"""

    def test_ある人が借りている備品を取得__1つ貸し出してから_その人が借りた備品だけが返る(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={'borrowed_by': 'Alice', 'due_date': tomorrow}
        )
        response = client.get('/api/equipment/borrowed-by/Alice')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]['id'] == 'eq1'
        assert data[0]['borrowed_by'] == 'Alice'

    def test_複数人が借りている場合_指定した人だけの備品が返る(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={'borrowed_by': 'Alice', 'due_date': tomorrow}
        )
        client.post(
            '/api/equipment/eq2/borrow',
            json={'borrowed_by': 'Bob', 'due_date': tomorrow}
        )
        response = client.get('/api/equipment/borrowed-by/Alice')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]['id'] == 'eq1'
        assert data[0]['borrowed_by'] == 'Alice'

    def test_誰も借りていない人で取得__空のリストが返る(self, client):
        response = client.get('/api/equipment/borrowed-by/Charlie')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 0

    def test_複数の備品を借りている場合_全ての備品が返る(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        client.post(
            '/api/equipment/eq1/borrow',
            json={'borrowed_by': 'Alice', 'due_date': tomorrow}
        )
        client.post(
            '/api/equipment/eq2/borrow',
            json={'borrowed_by': 'Alice', 'due_date': tomorrow}
        )
        response = client.get('/api/equipment/borrowed-by/Alice')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        eq_ids = [item['id'] for item in data]
        assert 'eq1' in eq_ids
        assert 'eq2' in eq_ids
        for item in data:
            assert item['borrowed_by'] == 'Alice'


class TestSearchEquipmentAcceptance:
    """Test: 備品を名前の一部で検索"""

    def test_プロで検索__プロジェクタが返る(self, client):
        response = client.get('/api/equipment/search?name=プロ')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]['name'] == 'プロジェクタ'

    def test_スピーカーで検索__スピーカーが返る(self, client):
        response = client.get('/api/equipment/search?name=スピーカー')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]['name'] == 'スピーカー'

    def test_コードで検索__延長コードが返る(self, client):
        response = client.get('/api/equipment/search?name=コード')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]['name'] == '延長コード'

    def test_イクで検索__マイクが返る(self, client):
        response = client.get('/api/equipment/search?name=イク')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]['name'] == 'マイク'

    def test_存在しない名前で検索__空のリストが返る(self, client):
        response = client.get('/api/equipment/search?name=存在しない')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 0

    def test_パラメータなしでアクセス__400で拒否される(self, client):
        response = client.get('/api/equipment/search')
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
