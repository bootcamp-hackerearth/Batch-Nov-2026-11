from flask import jsonify, request


def read_json_body():
    body = request.get_json(silent=True)
    if isinstance(body, dict):
        return body, None

    response = jsonify({
        "detail": [{
            "loc": ["body"],
            "msg": "Input should be a valid dictionary",
            "type": "model_type"
        }]
    })
    return None, (response, 422)


def validation_error(field, message, error_type="value_error"):
    response = jsonify({
        "detail": [{
            "loc": ["body", field],
            "msg": message,
            "type": error_type
        }]
    })
    return response, 422


def read_integer(value, field, required=False, default=None):
    if value is None:
        if required:
            return None, validation_error(
                field, "Field required", "missing"
            )
        return default, None

    if isinstance(value, bool):
        return None, validation_error(
            field, "Input should be a valid integer", "int_parsing"
        )

    try:
        parsed_value = int(value)
    except (TypeError, ValueError, OverflowError):
        return None, validation_error(
            field, "Input should be a valid integer", "int_parsing"
        )

    if isinstance(value, float) and not value.is_integer():
        return None, validation_error(
            field, "Input should be a valid integer", "int_from_float"
        )

    return parsed_value, None


def read_number(value, field, default=None, required=False):
    if value is None:
        if required:
            return None, validation_error(
                field, "Field required", "missing"
            )
        return default, None

    if isinstance(value, bool):
        return None, validation_error(
            field, "Input should be a valid number", "float_type"
        )

    try:
        return float(value), None
    except (TypeError, ValueError, OverflowError):
        return None, validation_error(
            field, "Input should be a valid number", "float_parsing"
        )
