# Src/Logics/reference_service.py
import uuid
import json
from Src.reposity_manager import reposity_manager
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Models.group_model import group_model
from Src.Models.storage_model import storage_model
from Src.Models.receipt_model import receipt_model
from Src.Models.transaction_model import transaction_model
from Src.Core.validator import validator, operation_exception
from Src.Dtos.nomenclature_dto import nomenclature_dto
from Src.Dtos.range_dto import range_dto
from Src.Dtos.category_dto import category_dto
from Src.Dtos.storage_dto import storage_dto
from Src.Core.common import common


class reference_service:
    __repo = reposity_manager()
    __cache = {}

    def __init__(self):
        self._refresh_cache()

    def _refresh_cache(self):
        self.__cache.clear()
        for key in reposity_manager.keys():
            for item in self.__repo.data.get(key, []):
                self.__cache[item.unique_code] = item

    @staticmethod
    def _get_model_class(ref_type: str):
        mapping = {
            "nomenclature": nomenclature_model,
            "range": range_model,
            "group": group_model,
            "storage": storage_model
        }
        cls = mapping.get(ref_type.lower())
        if not cls:
            raise operation_exception(f"Неизвестный тип справочника: {ref_type}")
        return cls

    @staticmethod
    def _get_dto_class(ref_type: str):
        mapping = {
            "nomenclature": nomenclature_dto,
            "range": range_dto,
            "group": category_dto,
            "storage": storage_dto
        }
        return mapping.get(ref_type.lower())

    @staticmethod
    def _get_repo_key(ref_type: str) -> str:
        mapping = {
            "nomenclature": reposity_manager.nomenclature_key(),
            "range": reposity_manager.range_key(),
            "group": reposity_manager.group_key(),
            "storage": reposity_manager.storage_key()
        }
        return mapping[ref_type.lower()]

    def _check_usage_before_delete(self, item):
        receipts = self.__repo.data.get(reposity_manager.receipt_key(), [])
        for receipt in receipts:
            for comp in receipt.composition:
                if comp.nomenclature == item:
                    raise operation_exception(f"Нельзя удалить «{item.name}» — используется в рецепте «{receipt.name}»")

        transactions = self.__repo.data.get(reposity_manager.transaction_key(), [])
        for tr in transactions:
            if tr.nomenclature == item:
                raise operation_exception(f"Нельзя удалить «{item.name}» — есть движения по складу")

    def get_all(self, ref_type: str):
        key = self._get_repo_key(ref_type)
        return self.__repo.data.get(key, [])

    def get_by_id(self, ref_type: str, item_id: str):
        item = self.__cache.get(item_id)
        if not item or not isinstance(item, self._get_model_class(ref_type)):
            raise operation_exception("Элемент не найден")
        return item

    def create(self, ref_type: str, dto_data: dict):
        dto_cls = self._get_dto_class(ref_type)
        dto = dto_cls().create(dto_data)
        if not dto.id:
            dto.id = uuid.uuid4().hex

        if ref_type == "nomenclature":
            item = nomenclature_model.from_dto(dto, self.__cache)
        elif ref_type == "range":
            item = range_model.from_dto(dto, self.__cache)
        elif ref_type == "group":
            item = group_model.from_dto(dto, self.__cache)
        elif ref_type == "storage":
            item = storage_model.from_dto(dto, self.__cache)

        key = self._get_repo_key(ref_type)
        self.__repo.data[key].append(item)
        self.__cache[item.unique_code] = item

        self._save_to_file()
        return item

    def update(self, ref_type: str, item_id: str, dto_data: dict):
        item = self.get_by_id(ref_type, item_id)
        dto = self._get_dto_class(ref_type)().create(dto_data)

        for field in common.get_fields(item, is_common=True):
            if hasattr(dto, field):
                setattr(item, field, getattr(dto, field))

        if ref_type == "nomenclature":
            if dto.range_id and dto.range_id in self.__cache:
                item.range = self.__cache[dto.range_id]
            if dto.category_id and dto.category_id in self.__cache:
                item.group = self.__cache[dto.category_id]

        self._save_to_file()
        return item

    def delete(self, ref_type: str, item_id: str):
        item = self.get_by_id(ref_type, item_id)
        self._check_usage_before_delete(item)

        key = self._get_repo_key(ref_type)
        self.__repo.data[key] = [i for i in self.__repo.data[key] if i.unique_code != item_id]
        self.__cache.pop(item_id, None)

        self._save_to_file()
        return True

    def _save_to_file(self):
        try:
            with open("default.json", "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            data = {}

        ref_block = {
            "storages": [],
            "categories": [],
            "ranges": [],
            "nomenclatures": []
        }

        for s in self.__repo.data.get(reposity_manager.storage_key(), []):
            ref_block["storages"].append(s.to_dto().__dict__)
        for g in self.__repo.data.get(reposity_manager.group_key(), []):
            d = g.to_dto().__dict__
            d.pop("range_id", None)
            d.pop("category_id", None)
            ref_block["categories"].append(d)
        for r in self.__repo.data.get(reposity_manager.range_key(), []):
            ref_block["ranges"].append(r.to_dto().__dict__)
        for n in self.__repo.data.get(reposity_manager.nomenclature_key(), []):
            ref_block["nomenclatures"].append(n.to_dto().__dict__)

        data["default_refenences"] = ref_block

        with open("default.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4, default=str)

        self._refresh_cache()