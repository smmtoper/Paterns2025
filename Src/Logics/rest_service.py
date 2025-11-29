from Src.Core.prototype import prototype
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Models.group_model import group_model
from Src.Models.storage_model import storage_model
from Src.Core.validator import validator, operation_exception

class reference_service:
    __data = {
        "nomenclature": [],
        "range": [],
        "group": [],
        "storage": []
    }

    def __init__(self):
        self.__observers = []

    def add_observer(self, observer):
        self.__observers.append(observer)

    def notify(self, event_type, obj):
        for observer in self.__observers:
            observer(event_type, obj)

    def get(self, reference_type, filter_obj=None):
        validator.validate(reference_type, str)
        if reference_type not in self.__data:
            raise operation_exception(f"Reference type {reference_type} not supported")
        items = self.__data[reference_type]
        if filter_obj is None:
            return items
        return prototype.filter(items, filter_obj)

    def add(self, reference_type, item):
        validator.validate(reference_type, str)
        if reference_type not in self.__data:
            raise operation_exception(f"Reference type {reference_type} not supported")
        self.__data[reference_type].append(item)
        self.notify(f"{reference_type}_added", item)

    def update(self, reference_type, item, filter_obj):
        validator.validate(reference_type, str)
        items = self.__data.get(reference_type, [])
        filtered = prototype.filter(items, filter_obj)
        if not filtered:
            raise operation_exception("Item not found for update")
        for old_item in filtered:
            index = items.index(old_item)
            items[index] = item
            self.notify(f"{reference_type}_updated", item)

    def delete(self, reference_type, filter_obj):
        validator.validate(reference_type, str)
        items = self.__data.get(reference_type, [])
        filtered = prototype.filter(items, filter_obj)
        if not filtered:
            raise operation_exception("Item not found for deletion")
        for old_item in filtered:
            self.__data[reference_type].remove(old_item)
            self.notify(f"{reference_type}_deleted", old_item)
