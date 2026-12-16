from enum import StrEnum

from blacksmith import (
    PathInfoField,
    PostBodyField,
    QueryStringField,
    Request,
    Response,
    URLSlug,
    register,
)


class SizeEnum(StrEnum):
    s = "S"
    m = "M"
    l = "L"


class PartialItem(Response):
    name: str = ""


class Item(Response):
    name: str = ""
    size: SizeEnum = SizeEnum.m


class CreateItem(Request):
    name: str = PostBodyField()
    size: SizeEnum = PostBodyField(SizeEnum.m)


class ListItem(Request):
    name: str | None = QueryStringField(None)


class GetItem(Request):
    item_name: URLSlug = PathInfoField()


class UpdateItem(GetItem):
    name: str | None = PostBodyField(None)
    size: SizeEnum | None = PostBodyField(None)


DeleteItem = GetItem

register(
    "api",
    "item",
    "api",
    None,
    collection_path="/items",
    collection_contract={
        "GET": (ListItem, PartialItem),
        "POST": (CreateItem, None),
    },
    path="/items/{item_name}",
    contract={
        "GET": (GetItem, Item),
        "PATCH": (UpdateItem, None),
        "DELETE": (DeleteItem, None),
    },
)
