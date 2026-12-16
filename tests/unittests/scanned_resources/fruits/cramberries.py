from blacksmith import PathInfoField, Request, Response, URLSlug

from .. import registry


class GetParam(Request):
    name: URLSlug = PathInfoField()


class GetResponse(Response):
    name: str
    weight: float


registry.register(
    "fruits",
    "cramberries",
    "fruits",
    "v1",
    "/cramberries/{name}",
    {"GET": (GetParam, GetResponse)},
)
