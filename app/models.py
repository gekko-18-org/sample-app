from datetime import datetime
from typing import Optional, List, Dict, Any


class Equipment:
    def __init__(self, id: str, name: str, description: str):
        self.id = id
        self.name = name
        self.description = description
        self.borrowed_by: Optional[str] = None
        self.due_date: Optional[str] = None
        self.history: List[Dict[str, Any]] = []

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'borrowed_by': self.borrowed_by,
            'due_date': self.due_date,
            'is_available': self.borrowed_by is None,
            'is_overdue': self.is_overdue(),
        }

    def is_overdue(self) -> bool:
        if self.borrowed_by is None or self.due_date is None:
            return False
        due_date_obj = datetime.strptime(self.due_date, '%Y-%m-%d').date()
        return due_date_obj < datetime.now().date()

    def is_due_soon(self) -> bool:
        if self.borrowed_by is None or self.due_date is None:
            return False
        due_date_obj = datetime.strptime(self.due_date, '%Y-%m-%d').date()
        days_until_due = (due_date_obj - datetime.now().date()).days
        return 0 <= days_until_due <= 3

    def record_borrow_event(self, borrowed_by: str, due_date: str):
        self.history.append({
            'event_type': 'borrowed',
            'timestamp': datetime.now().isoformat(),
            'borrowed_by': borrowed_by,
            'due_date': due_date,
        })

    def record_return_event(self, returned_by: str):
        self.history.append({
            'event_type': 'returned',
            'timestamp': datetime.now().isoformat(),
            'returned_by': returned_by,
        })

    def record_extend_event(self, new_due_date: str, previous_due_date: str):
        self.history.append({
            'event_type': 'extended',
            'timestamp': datetime.now().isoformat(),
            'new_due_date': new_due_date,
            'previous_due_date': previous_due_date,
        })


equipment_database = {
    'eq1': Equipment('eq1', 'プロジェクタ', 'HD対応プロジェクタ'),
    'eq2': Equipment('eq2', 'スピーカー', 'ワイヤレススピーカー'),
    'eq3': Equipment('eq3', 'マイク', 'コンデンサーマイク'),
    'eq4': Equipment('eq4', '延長コード', '10m延長コード'),
    'eq5': Equipment('eq5', 'ホワイトボード', '1.2m x 1.8mホワイトボード'),
}
