"""Acceptance tests for equipment management API."""
import pytest
import json
from datetime import datetime, timedelta


class TestEquipmentListAcceptance:
    """Test: 備品一覧を GET /api/equipment で取得"""

    def test_get_equipment_list__returns_200_with_json_array(self, client):
        response = client.get('/api/equipment')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) > 0


class TestAvailableEquipmentAcceptance:
    """Test: 利用可能な備品のみを GET /api/equipment/available で取得"""

    def test_get_available_equipment__returns_only_available_items(self, client):
        response = client.get('/api/equipment/available')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        for item in data:
            assert item.get('is_available') is True


class TestBorrowWithValidDateAcceptance:
    """Test: 貸し出す（有効な日付）"""

    def test_borrow_equipment_with_valid_date__returns_201_created(self, client):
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

    def test_borrow_equipment_with_past_date__returns_400_error(self, client):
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

    def test_borrow_already_borrowed_equipment__returns_400_error(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        # First borrow
        client.post(
            '/api/equipment/eq2/borrow',
            json={'borrowed_by': 'Charlie', 'due_date': tomorrow}
        )
        # Try to borrow again
        response = client.post(
            '/api/equipment/eq2/borrow',
            json={'borrowed_by': 'David', 'due_date': tomorrow}
        )
        assert response.status_code == 400
        data = response.get_json()
        assert 'この備品は既に貸し出されています' in data['error']


class TestReturnBorrowedEquipmentAcceptance:
    """Test: 返却する（貸し出し中の備品）"""

    def test_return_borrowed_equipment__returns_200_and_becomes_available(self, client):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        # Borrow
        client.post(
            '/api/equipment/eq3/borrow',
            json={'borrowed_by': 'Eve', 'due_date': tomorrow}
        )
        # Return
        response = client.post('/api/equipment/eq3/return')
        assert response.status_code == 200
        data = response.get_json()
        assert data['equipment']['is_available'] is True
        assert data['equipment']['borrowed_by'] is None


class TestReturnNotBorrowedEquipmentAcceptance:
    """Test: 返却する（貸し出してない備品）"""

    def test_return_not_borrowed_equipment__returns_400_error(self, client):
        response = client.post('/api/equipment/eq1/return')
        assert response.status_code == 400
        data = response.get_json()
        assert 'この備品は貸し出されていません' in data['error']


class TestNonexistentEquipmentAcceptance:
    """Test: 存在しない備品にアクセス"""

    def test_get_nonexistent_equipment__returns_404_not_found(self, client):
        response = client.get('/api/equipment/nonexistent')
        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data


class TestInvalidJsonAcceptance:
    """Test: 無効な JSON をリクエスト"""

    def test_borrow_with_invalid_json__returns_400_error(self, client):
        response = client.post(
            '/api/equipment/eq1/borrow',
            data='invalid json',
            content_type='application/json'
        )
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
