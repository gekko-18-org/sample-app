from flask import Blueprint, jsonify, request
from app.models import equipment_database, Equipment
from datetime import datetime
import re

equipment_bp = Blueprint('equipment', __name__, url_prefix='/api/equipment')


@equipment_bp.route('', methods=['GET'])
def list_equipment():
    """備品一覧を取得"""
    equipment_list = [equipment.to_dict() for equipment in equipment_database.values()]
    return jsonify(equipment_list)


@equipment_bp.route('/<equipment_id>', methods=['GET'])
def get_equipment(equipment_id):
    """指定した備品の詳細を取得"""
    if equipment_id not in equipment_database:
        return jsonify({'error': '備品が見つかりません'}), 404

    equipment = equipment_database[equipment_id]
    return jsonify(equipment.to_dict())


@equipment_bp.route('/<equipment_id>/borrow', methods=['POST'])
def borrow_equipment(equipment_id):
    """備品を貸し出す"""
    if equipment_id not in equipment_database:
        return jsonify({'error': '備品が見つかりません'}), 404

    equipment = equipment_database[equipment_id]

    if equipment.borrowed_by is not None:
        return jsonify({'error': 'この備品は既に貸し出されています'}), 400

    try:
        data = request.get_json(force=False)
    except Exception:
        return jsonify({'error': 'リクエスト本文は JSON オブジェクトで指定してください'}), 400

    if not isinstance(data, dict):
        return jsonify({'error': 'リクエスト本文は JSON オブジェクトで指定してください'}), 400

    if 'borrowed_by' not in data or 'due_date' not in data:
        return jsonify({'error': '借りる人と返却期限を指定してください'}), 400

    borrowed_by = data['borrowed_by']
    due_date = data['due_date']

    if not isinstance(borrowed_by, str):
        return jsonify({'error': '借りる人は文字列で指定してください'}), 400

    if not isinstance(due_date, str):
        return jsonify({'error': '返却期限は文字列で指定してください'}), 400

    if not borrowed_by or not borrowed_by.strip():
        return jsonify({'error': '借りる人に空白以外の文字を指定してください'}), 400

    if not due_date:
        return jsonify({'error': '返却期限を指定してください'}), 400

    if not re.match(r'^\d{4}-\d{2}-\d{2}$', due_date):
        return jsonify({'error': '返却期限は YYYY-MM-DD 形式で指定してください'}), 400

    try:
        due_date_obj = datetime.strptime(due_date, '%Y-%m-%d')
    except ValueError:
        return jsonify({'error': '返却期限は YYYY-MM-DD 形式で指定してください'}), 400

    if due_date_obj.date() < datetime.now().date():
        return jsonify({'error': '返却期限は今日以降の日付を指定してください'}), 400

    equipment.borrowed_by = borrowed_by
    equipment.due_date = due_date
    equipment.record_borrow_event(borrowed_by, due_date)

    return jsonify({
        'message': '貸し出しました',
        'equipment': equipment.to_dict()
    }), 201


@equipment_bp.route('/<equipment_id>/return', methods=['POST'])
def return_equipment(equipment_id):
    """備品を返却する"""
    if equipment_id not in equipment_database:
        return jsonify({'error': '備品が見つかりません'}), 404

    equipment = equipment_database[equipment_id]

    if equipment.borrowed_by is None:
        return jsonify({'error': 'この備品は貸し出されていません'}), 400

    borrowed_by = equipment.borrowed_by
    equipment.borrowed_by = None
    equipment.due_date = None
    equipment.record_return_event(borrowed_by)

    return jsonify({
        'message': f'{borrowed_by}さんから返却を受け付けました',
        'equipment': equipment.to_dict()
    }), 200


@equipment_bp.route('/<equipment_id>/history', methods=['GET'])
def get_equipment_history(equipment_id):
    """指定した備品の貸し出し履歴を取得"""
    if equipment_id not in equipment_database:
        return jsonify({'error': '備品が見つかりません'}), 404

    equipment = equipment_database[equipment_id]
    return jsonify(equipment.history)


@equipment_bp.route('/available', methods=['GET'])
def list_available_equipment():
    """利用可能な備品一覧を取得"""
    available = [
        equipment.to_dict()
        for equipment in equipment_database.values()
        if equipment.borrowed_by is None
    ]
    return jsonify(available)


@equipment_bp.route('/borrowed', methods=['GET'])
def list_borrowed_equipment():
    """貸し出し中の備品一覧を取得"""
    borrowed = [
        equipment.to_dict()
        for equipment in equipment_database.values()
        if equipment.borrowed_by is not None
    ]
    return jsonify(borrowed)


@equipment_bp.route('/overdue', methods=['GET'])
def list_overdue_equipment():
    """返却期限を過ぎた備品一覧を取得"""
    overdue = [
        equipment.to_dict()
        for equipment in equipment_database.values()
        if equipment.is_overdue()
    ]
    return jsonify(overdue)


@equipment_bp.route('/due-soon', methods=['GET'])
def list_due_soon_equipment():
    """返却期限が3日以内の備品一覧を取得"""
    due_soon = [
        equipment.to_dict()
        for equipment in equipment_database.values()
        if equipment.is_due_soon()
    ]
    return jsonify(due_soon)


@equipment_bp.route('/borrowed-by/<borrower_name>', methods=['GET'])
def list_borrowed_by(borrower_name):
    """指定した人が借りている備品一覧を取得"""
    borrowed = [
        equipment.to_dict()
        for equipment in equipment_database.values()
        if equipment.borrowed_by == borrower_name
    ]
    return jsonify(borrowed)


@equipment_bp.route('/search', methods=['GET'])
def search_equipment():
    """備品を名前の一部で検索"""
    name = request.args.get('name')

    if name is None:
        return jsonify({'error': '検索キーワード name を指定してください'}), 400

    results = [
        equipment.to_dict()
        for equipment in equipment_database.values()
        if name in equipment.name
    ]
    return jsonify(results)


@equipment_bp.route('/<equipment_id>/extend-due-date', methods=['POST'])
def extend_due_date(equipment_id):
    """備品の返却期限を延長する"""
    if equipment_id not in equipment_database:
        return jsonify({'error': '備品が見つかりません'}), 404

    equipment = equipment_database[equipment_id]

    if equipment.borrowed_by is None:
        return jsonify({'error': 'この備品は貸し出されていません'}), 400

    try:
        data = request.get_json(force=False)
    except Exception:
        return jsonify({'error': 'リクエスト本文は JSON オブジェクトで指定してください'}), 400

    if not isinstance(data, dict):
        return jsonify({'error': 'リクエスト本文は JSON オブジェクトで指定してください'}), 400

    if 'new_due_date' not in data:
        return jsonify({'error': '新しい返却期限を指定してください'}), 400

    new_due_date = data['new_due_date']

    if not isinstance(new_due_date, str):
        return jsonify({'error': '返却期限は文字列で指定してください'}), 400

    if not new_due_date:
        return jsonify({'error': '返却期限を指定してください'}), 400

    if not re.match(r'^\d{4}-\d{2}-\d{2}$', new_due_date):
        return jsonify({'error': '返却期限は YYYY-MM-DD 形式で指定してください'}), 400

    try:
        new_due_date_obj = datetime.strptime(new_due_date, '%Y-%m-%d')
    except ValueError:
        return jsonify({'error': '返却期限は YYYY-MM-DD 形式で指定してください'}), 400

    if new_due_date_obj.date() < datetime.now().date():
        return jsonify({'error': '返却期限は今日以降の日付を指定してください'}), 400

    old_due_date = equipment.due_date
    equipment.due_date = new_due_date
    equipment.record_extend_event(new_due_date, old_due_date)

    return jsonify({
        'message': '返却期限を延長しました',
        'equipment': equipment.to_dict(),
        'previous_due_date': old_due_date
    }), 200
