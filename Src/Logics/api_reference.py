from Src.Logics.reference_service import reference_service

_ref = reference_service()

def api_get_reference(reference_type: str, item_id=None, filter_field=None, filter_value=None):
    if item_id is None and filter_field is None:
        return _ref.get(reference_type)
    return _ref.get(reference_type, item_id=item_id, filter_field=filter_field, filter_value=filter_value)

def api_put_reference(reference_type: str, body):
    return _ref.add(reference_type, body)

def api_patch_reference(reference_type: str, item_id, body):
    return _ref.update(reference_type, item_id, body)

def api_delete_reference(reference_type: str, item_id):
    return _ref.delete(reference_type, item_id)
