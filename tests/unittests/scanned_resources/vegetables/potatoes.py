from blacksmith import PathInfoField, Request, Response, URLSlug

from .. import registry


class GetParam(Request):
    name: URLSlug = PathInfoField()


class GetResponse(Response):
    name: str
    weight: float


registry.register(
    "vegetables",
    "potatoes",
    "vegetables",
    "v1",
    "/potatoes/{name}",
    {"GET": (GetParam, GetResponse)},
)
