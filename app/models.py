from datetime import datetime
from typing import Optional


class Equipment:
    def __init__(self, id: str, name: str, description: str):
        self.id = id
        self.name = name
        self.description = description
        self.borrowed_by: Optional[str] = None
        self.due_date: Optional[str] = None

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


equipment_database = {
    'eq1': Equipment('eq1', 'プロジェクタ', 'HD対応プロジェクタ'),
    'eq2': Equipment('eq2', 'スピーカー', 'ワイヤレススピーカー'),
    'eq3': Equipment('eq3', 'マイク', 'コンデンサーマイク'),
    'eq4': Equipment('eq4', '延長コード', '10m延長コード'),
    'eq5': Equipment('eq5', 'ホワイトボード', '1.2m x 1.8mホワイトボード'),
}
