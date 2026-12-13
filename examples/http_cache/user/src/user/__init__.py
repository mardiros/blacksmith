import asyncio

import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

USERS = {
    "naruto": {
        "username": "naruto",
        "firstname": "Naruto",
        "lastname": "Uzumaki",
        "email": "naruto@konoa.city",
        "roles": ["genin"],
    },
    "hinata": {
        "username": "hinata",
        "firstname": "Hinata",
        "lastname": "Hyûga",
        "email": "hinata@konoa.city",
        "roles": ["chunin"],
    },
}


async def show_user(request):
    username = request.path_params["username"]
    await asyncio.sleep(1.0)
    try:
        return JSONResponse(
            USERS[username], headers={"Cache-Control": "max-age=5, public"}
        )
    except KeyError:
        return JSONResponse({"detail": "user not found"}, status_code=404)


routes = [
    Route("/v1/users/{username}", show_user, methods=["GET"]),
]

app = Starlette(routes=routes, debug=True)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
