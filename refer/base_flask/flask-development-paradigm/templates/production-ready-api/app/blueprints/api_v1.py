# templates/production-ready-api/app/blueprints/api_v1.py
"""API v1 blueprint — example CRUD endpoints."""
from flask import Blueprint, request
from app.responses import success_response, error_response, paginated_response
from app.errors import APIException
from app.services.example_service import ItemService

api_v1_bp = Blueprint('api_v1', __name__, url_prefix='/api/v1')


# ── List Items ───────────────────────────────────────────

@api_v1_bp.route('/items', methods=['GET'])
def list_items():
    """GET /api/v1/items — List items with pagination."""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)

    if page < 1 or per_page < 1:
        raise APIException(
            'page and per_page must be positive integers',
            error_code='invalid_pagination',
            details={'page': page, 'per_page': per_page},
        )

    items, total = ItemService.get_items(page=page, per_page=per_page)
    return paginated_response(items, page, per_page, total)


# ── Get Single Item ──────────────────────────────────────

@api_v1_bp.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """GET /api/v1/items/<id> — Get a single item."""
    item = ItemService.get_item(item_id)
    if item is None:
        raise APIException(
            f'Item {item_id} not found',
            status_code=404,
            error_code='item_not_found',
            details={'item_id': item_id},
        )
    return success_response(data=item, message='Item retrieved')


# ── Create Item ──────────────────────────────────────────

@api_v1_bp.route('/items', methods=['POST'])
def create_item():
    """POST /api/v1/items — Create a new item."""
    data = request.get_json(silent=True)
    if not data:
        raise APIException(
            'Request body must be valid JSON',
            error_code='invalid_json',
        )

    name = data.get('name')
    description = data.get('description', '')

    if not name:
        raise APIException(
            "'name' field is required",
            error_code='validation_error',
            details={'missing_fields': ['name']},
        )

    if len(name) > 255:
        raise APIException(
            "'name' must be 255 characters or fewer",
            error_code='validation_error',
            details={'field': 'name', 'max_length': 255},
        )

    item = ItemService.create_item(name=name, description=description)
    return success_response(data=item, message='Item created', status_code=201)


# ── Update Item ──────────────────────────────────────────

@api_v1_bp.route('/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    """PUT /api/v1/items/<id> — Update an existing item."""
    data = request.get_json(silent=True)
    if not data:
        raise APIException(
            'Request body must be valid JSON',
            error_code='invalid_json',
        )

    item = ItemService.get_item(item_id)
    if item is None:
        raise APIException(
            f'Item {item_id} not found',
            status_code=404,
            error_code='item_not_found',
            details={'item_id': item_id},
        )

    name = data.get('name', item['name'])
    description = data.get('description', item.get('description', ''))

    updated = ItemService.update_item(
        item_id, name=name, description=description
    )
    return success_response(data=updated, message='Item updated')


# ── Delete Item ──────────────────────────────────────────

@api_v1_bp.route('/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """DELETE /api/v1/items/<id> — Delete an item."""
    deleted = ItemService.delete_item(item_id)
    if not deleted:
        raise APIException(
            f'Item {item_id} not found',
            status_code=404,
            error_code='item_not_found',
            details={'item_id': item_id},
        )
    return success_response(data=None, message='Item deleted', status_code=200)
