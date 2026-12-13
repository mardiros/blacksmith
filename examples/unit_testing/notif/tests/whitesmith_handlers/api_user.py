from notif.resources.user import User
from pydantic import BaseModel, Field
from whitesmith import HTTPResponse, router

from blacksmith import HTTPRequest


class NotFound(BaseModel):
    message: str = Field(default="Resource not found")


USERS = {
    "naruto": User(
        username="naruto",
        firstname="Naruto",
        lastname="Uzumaki",
        email="naruto@konoha.city",
        roles=["genin"],
    ),
    "hinata": User(
        username="hinata",
        firstname="Hinata",
        lastname="Hyûga",
        email="hinata@konoha.city",
        roles=["chunin"],
    ),
}


@router.get("http://user.v1/users/{username}")
def api_user_users_get(
    req: HTTPRequest,
) -> HTTPResponse[User | NotFound]:
    username = req.path["username"]
    if username not in USERS:
        return HTTPResponse(NotFound(), http_status=404)
    return HTTPResponse(
        USERS[username],
    )
