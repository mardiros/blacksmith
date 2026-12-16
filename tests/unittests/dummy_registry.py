from blacksmith import PathInfoField, Request, Response, URLSlug
from blacksmith.domain.model import PostBodyField
from blacksmith.domain.registry import Registry


class GetParam(Request):
    name: URLSlug = PathInfoField()


class PostParam(Request):
    name: str = PostBodyField()
    age: int = PostBodyField()


class GetResponse(Response):
    name: str
    age: int


dummy_registry = Registry()
dummy_registry.register(
    "api",
    "dummies",
    "dummy",
    "v1",
    "/dummies/{name}",
    {"GET": (GetParam, GetResponse)},
)
