from Src.Core.abstract_model import abstact_model
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Core.validator import validator

class receipt_item_model(abstact_model):
    __nomenclature: nomenclature_model = None
    __range: range_model = None
    __value: float = 0.0

    @property
    def nomenclature(self) -> nomenclature_model:
        return self.__nomenclature

    @nomenclature.setter
    def nomenclature(self, value: nomenclature_model):
        validator.validate(value, nomenclature_model)
        self.__nomenclature = value

    @property
    def range(self) -> range_model:
        return self.__range

    @range.setter
    def range(self, value: range_model):
        validator.validate(value, range_model)
        self.__range = value

    @property
    def value(self) -> float:
        return self.__value

    @value.setter
    def value(self, value: float):
        validator.validate(value, (int, float))
        self.__value = float(value)

    @staticmethod
    def create(nomenclature: nomenclature_model, range: range_model, value: float):
        item = receipt_item_model()
        item.nomenclature = nomenclature
        item.range = range
        item.value = value
        return item