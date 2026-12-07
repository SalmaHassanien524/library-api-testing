"""JSON Schemas for the API contract tests."""

BOOK = {
    "type": "object",
    "required": ["id", "title", "author", "isbn", "copies", "available"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "title": {"type": "string", "minLength": 1},
        "author": {"type": "string", "minLength": 1},
        "isbn": {"type": "string", "pattern": "^[0-9]{13}$"},
        "copies": {"type": "integer", "minimum": 0},
        "available": {"type": "integer", "minimum": 0},
    },
}

MEMBER = {
    "type": "object",
    "required": ["id", "name", "email"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "name": {"type": "string", "minLength": 1},
        "email": {"type": "string"},
    },
}

LOAN = {
    "type": "object",
    "required": ["id", "book_id", "member_id", "loan_date", "due_date", "return_date", "fee"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "book_id": {"type": "integer"},
        "member_id": {"type": "integer"},
        "loan_date": {"type": "string", "format": "date"},
        "due_date": {"type": "string", "format": "date"},
        "return_date": {"type": ["string", "null"]},
        "fee": {"type": "number", "minimum": 0},
    },
}

ERROR = {
    "type": "object",
    "required": ["detail"],
    "properties": {"detail": {}},
}
