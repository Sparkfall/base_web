# templates/production-ready-api/app/responses.py
"""Unified API response formatting helpers."""


def success_response(data=None, message='OK', status_code=200, meta=None):
    """Build a success response.

    Args:
        data: The response payload (dict, list, or None).
        message: Human-readable success message.
        status_code: HTTP status code (default 200).
        meta: Optional metadata dict (pagination info, etc.).

    Returns:
        Tuple of (response_dict, status_code) for Flask view functions.
    """
    body = {
        'success': True,
        'message': message,
        'data': data if data is not None else {},
    }
    if meta:
        body['meta'] = meta
    return body, status_code


def error_response(message, status_code=400, error_code=None, details=None):
    """Build an error response.

    Args:
        message: Human-readable error description.
        status_code: HTTP status code (default 400).
        error_code: Machine-readable error code string.
        details: Optional dict with field-level details.

    Returns:
        Tuple of (response_dict, status_code).
    """
    body = {
        'success': False,
        'error': error_code or 'error',
        'message': message,
        'status_code': status_code,
        'details': details or {},
    }
    return body, status_code


def paginated_response(items, page, per_page, total):
    """Build a paginated success response.

    Args:
        items: List of data items for the current page.
        page: Current page number.
        per_page: Number of items per page.
        total: Total number of items across all pages.

    Returns:
        Tuple of (response_dict, status_code).
    """
    return success_response(
        data=items,
        meta={
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page if per_page > 0 else 0,
            },
        },
    )
