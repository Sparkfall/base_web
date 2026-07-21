# examples/blueprint_example.py
"""Blueprint example — Flask 3.1.x, Python 3.10+."""
from flask import Blueprint, jsonify, request, current_app, g, abort, url_for

# ── Blueprint Definition ─────────────────────────────────────
# Blueprint name = 'products', used in url_for('products.list_products')
# url_prefix = '/products' — all routes are under /products
# template_folder = 'templates' — templates at blueprints/products/templates/
products_bp = Blueprint(
    'products',
    __name__,
    url_prefix='/products',
    template_folder='templates',
    static_folder='static',
)


# ── Before Request Hook ─────────────────────────────────────
@products_bp.before_request
def log_product_access():
    """Example: log every access to product routes."""
    g.request_id = request.headers.get('X-Request-ID', 'unknown')
    current_app.logger.info(
        'Product API accessed: %s %s [request_id=%s]',
        request.method, request.path, g.request_id
    )


# ── View Functions ──────────────────────────────────────────

@products_bp.route('/')
def list_products():
    """GET /products — List products with optional filtering."""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    category = request.args.get('category')

    # In a real app: call service layer
    products = [
        {'id': 1, 'name': 'Widget', 'category': 'tools'},
        {'id': 2, 'name': 'Gadget', 'category': 'electronics'},
    ]

    if category:
        products = [p for p in products if p['category'] == category]

    return jsonify({
        'data': products,
        'meta': {'page': page, 'per_page': per_page, 'total': len(products)},
    })


@products_bp.route('/<int:product_id>')
def get_product(product_id):
    """GET /products/<id> — Get a single product."""
    # In a real app: call service layer
    if product_id == 999:
        abort(404, description=f'Product {product_id} not found')

    return jsonify({
        'data': {'id': product_id, 'name': 'Sample Product'},
    })


@products_bp.route('/', methods=['POST'])
def create_product():
    """POST /products — Create a new product."""
    data = request.get_json(silent=True)
    if not data:
        abort(400, description='Request body must be valid JSON')

    name = data.get('name')
    if not name:
        abort(400, description="'name' is required")

    # In a real app: call service layer
    new_product = {'id': 3, 'name': name, 'status': 'created'}

    # url_for example
    location = url_for('.get_product', product_id=new_product['id'])

    return jsonify({'data': new_product}), 201, {'Location': location}


# ── Blueprint Error Handlers ────────────────────────────────

@products_bp.errorhandler(404)
def product_not_found(error):
    return jsonify({
        'error': 'product_not_found',
        'message': str(error),
        'status_code': 404,
    }), 404


@products_bp.errorhandler(400)
def bad_product_request(error):
    return jsonify({
        'error': 'bad_request',
        'message': str(error),
        'status_code': 400,
    }), 400
