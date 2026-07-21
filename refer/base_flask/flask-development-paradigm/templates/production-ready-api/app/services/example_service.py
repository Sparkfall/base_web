# templates/production-ready-api/app/services/example_service.py
"""Example service layer — business logic separated from HTTP concerns.

Services never import `request`, `session`, or Flask route decorators.
They receive plain Python data and return plain Python data.
"""


class ItemService:
    """Service for managing items. Uses in-memory storage for the demo.

    In a real application, this would use a database via SQLAlchemy
    or another ORM. The pattern is identical:
      - Service receives validated data
      - Performs business logic
      - Returns plain dicts/lists (not Flask responses)
    """

    # In-memory store for demonstration
    _store = {}
    _next_id = 1

    @classmethod
    def get_items(cls, page=1, per_page=20):
        """Get paginated list of items.

        Args:
            page: Page number (1-indexed).
            per_page: Number of items per page.

        Returns:
            Tuple of (items_list, total_count).
        """
        all_items = [
            {'id': item_id, **data}
            for item_id, data in cls._store.items()
        ]
        total = len(all_items)
        start = (page - 1) * per_page
        end = start + per_page
        return all_items[start:end], total

    @classmethod
    def get_item(cls, item_id):
        """Get a single item by ID.

        Returns:
            Item dict or None.
        """
        data = cls._store.get(item_id)
        if data is None:
            return None
        return {'id': item_id, **data}

    @classmethod
    def create_item(cls, name, description=''):
        """Create a new item.

        Args:
            name: Item name (required).
            description: Optional description.

        Returns:
            Created item dict.
        """
        item_id = cls._next_id
        cls._next_id += 1
        cls._store[item_id] = {
            'name': name,
            'description': description,
        }
        return {'id': item_id, 'name': name, 'description': description}

    @classmethod
    def update_item(cls, item_id, name=None, description=None):
        """Update an existing item.

        Returns:
            Updated item dict or None if not found.
        """
        if item_id not in cls._store:
            return None

        if name is not None:
            cls._store[item_id]['name'] = name
        if description is not None:
            cls._store[item_id]['description'] = description

        return {'id': item_id, **cls._store[item_id]}

    @classmethod
    def delete_item(cls, item_id):
        """Delete an item by ID.

        Returns:
            True if deleted, False if not found.
        """
        if item_id not in cls._store:
            return False
        del cls._store[item_id]
        return True
