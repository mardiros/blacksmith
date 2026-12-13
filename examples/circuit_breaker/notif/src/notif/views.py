import email as emaillib
import smtplib
from textwrap import dedent

from prometheus_client import CONTENT_TYPE_LATEST, REGISTRY, generate_latest
from purgatory import AsyncRedisUnitOfWork
from starlette.applications import Starlette
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

import blacksmith
from blacksmith import (
    AsyncCircuitBreakerMiddleware,
    AsyncClientFactory,
    AsyncConsulDiscovery,
    AsyncPrometheusMiddleware,
    HTTPError,
    PrometheusMetrics,
    ResponseBox,
)
from notif.resources.user import User

app = Starlette(debug=True)

sd = AsyncConsulDiscovery()
metrics = PrometheusMetrics()
cli = (
    AsyncClientFactory(sd)
    .add_middleware(
        AsyncCircuitBreakerMiddleware(
            3,
            30,
            metrics=metrics,
            uow=AsyncRedisUnitOfWork("redis://redis/0"),
        ),
    )
    .add_middleware(AsyncPrometheusMiddleware(metrics))
)


async def send_email(user: User, message: str):
    email_content = dedent(
        f"""\
        Subject: notification
        From: notification@localhost
        To: "{user.firstname} {user.lastname}" <{user.email}>

        {message}
        """
    )
    msg = emaillib.message_from_string(email_content)

    srv = await sd.resolve("smtp", None)
    # XXX Synchronous socket here, OK for the example
    # real code should use aiosmtplib
    s = smtplib.SMTP(srv.address, int(srv.port))
    s.send_message(msg)
    s.quit()


async def get_notif(request):
    return JSONResponse({"detail": "Use POST"}, status_code=200)


async def post_notif(request):
    body = await request.json()
    api_user = await cli("api_user")

    ruser: ResponseBox[User, HTTPError] = await api_user.users.get(
        {"username": body["username"]}
    )
    if ruser.is_ok():
        user = ruser.unwrap()
        await send_email(user, body["message"])
        return JSONResponse({"detail": f"{user.email} accepted"}, status_code=202)

    return JSONResponse(
        {"detail": f"{body['username']} not delivered"}, status_code=500
    )


async def get_metrics(request):
    resp = Response(
        generate_latest(REGISTRY),
        media_type=CONTENT_TYPE_LATEST,
    )
    return resp


routes = [
    Route("/metrics", get_metrics, methods=["GET"]),
    Route("/v1/notification", get_notif, methods=["GET"]),
    Route("/v1/notification", post_notif, methods=["POST"]),
]


async def lifespan(app: Starlette):
    blacksmith.scan("notif.resources")
    await cli.initialize()
    yield


app = Starlette(routes=routes, lifespan=lifespan)
