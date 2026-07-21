# templates/production-ready-api/tests/test_api_v1.py
"""Tests for API v1 endpoints."""


class TestListItems:
    """Tests for GET /api/v1/items."""

    def test_returns_empty_list(self, client):
        response = client.get('/api/v1/items')
        assert response.status_code == 200
        data = response.json
        assert data['success'] is True
        assert isinstance(data['data'], list)
        assert 'pagination' in data['meta']

    def test_pagination_defaults(self, client):
        response = client.get('/api/v1/items')
        meta = response.json['meta']['pagination']
        assert meta['page'] == 1
        assert meta['per_page'] == 20

    def test_custom_pagination(self, client):
        response = client.get('/api/v1/items', query_string={'page': 2, 'per_page': 5})
        assert response.status_code == 200
        meta = response.json['meta']['pagination']
        assert meta['page'] == 2
        assert meta['per_page'] == 5

    def test_invalid_pagination(self, client):
        response = client.get('/api/v1/items', query_string={'page': -1})
        assert response.status_code == 400


class TestCreateItem:
    """Tests for POST /api/v1/items."""

    def test_create_success(self, client):
        response = client.post('/api/v1/items', json={
            'name': 'Test Item',
            'description': 'A test item',
        })
        assert response.status_code == 201
        data = response.json
        assert data['success'] is True
        assert data['data']['name'] == 'Test Item'
        assert data['data']['id'] is not None

    def test_create_missing_name(self, client):
        response = client.post('/api/v1/items', json={
            'description': 'No name here',
        })
        assert response.status_code == 400

    def test_create_invalid_json(self, client):
        response = client.post(
            '/api/v1/items',
            data='invalid',
            content_type='application/json',
        )
        assert response.status_code == 400


class TestGetItem:
    """Tests for GET /api/v1/items/<id>."""

    def test_get_created_item(self, client):
        # Create an item first
        create_resp = client.post('/api/v1/items', json={'name': 'Find Me'})
        item_id = create_resp.json['data']['id']

        # Now fetch it
        response = client.get(f'/api/v1/items/{item_id}')
        assert response.status_code == 200
        assert response.json['data']['name'] == 'Find Me'

    def test_get_nonexistent(self, client):
        response = client.get('/api/v1/items/99999')
        assert response.status_code == 404


class TestUpdateItem:
    """Tests for PUT /api/v1/items/<id>."""

    def test_update_success(self, client):
        # Create then update
        create_resp = client.post('/api/v1/items', json={'name': 'Original'})
        item_id = create_resp.json['data']['id']

        response = client.put(f'/api/v1/items/{item_id}', json={
            'name': 'Updated',
            'description': 'New description',
        })
        assert response.status_code == 200
        assert response.json['data']['name'] == 'Updated'
        assert response.json['data']['description'] == 'New description'

    def test_update_partial(self, client):
        # Create then partially update
        create_resp = client.post('/api/v1/items', json={
            'name': 'Partial',
            'description': 'Original desc',
        })
        item_id = create_resp.json['data']['id']

        response = client.put(f'/api/v1/items/{item_id}', json={
            'name': 'Only Name Changed',
        })
        assert response.status_code == 200
        assert response.json['data']['name'] == 'Only Name Changed'
        # Description should be preserved
        assert response.json['data']['description'] == 'Original desc'

    def test_update_nonexistent(self, client):
        response = client.put('/api/v1/items/99999', json={'name': 'Nope'})
        assert response.status_code == 404


class TestDeleteItem:
    """Tests for DELETE /api/v1/items/<id>."""

    def test_delete_success(self, client):
        create_resp = client.post('/api/v1/items', json={'name': 'Delete Me'})
        item_id = create_resp.json['data']['id']

        response = client.delete(f'/api/v1/items/{item_id}')
        assert response.status_code == 200
        assert response.json['success'] is True

        # Verify it's gone
        get_resp = client.get(f'/api/v1/items/{item_id}')
        assert get_resp.status_code == 404

    def test_delete_nonexistent(self, client):
        response = client.delete('/api/v1/items/99999')
        assert response.status_code == 404
