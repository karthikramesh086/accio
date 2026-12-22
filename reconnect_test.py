import asyncio
import json
import os
import django
import websockets

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.production"
)

django.setup()

from matches.models import Ball
from asgiref.sync import sync_to_async


@sync_to_async
def latest_seq():
    return (
        Ball.objects.filter(match_id="demo")
        .order_by("-seq")
        .values_list("seq", flat=True)
        .first() or 0
    )


async def receive_ball(ws):
    async with asyncio.timeout(30):
        while True:
            data = json.loads(await ws.recv())

            if data.get("type") == "ball":
                return data["seq"]


async def main():

    base = "ws://127.0.0.1:8000/ws?matchId=demo"
    origin = "http://127.0.0.1:8000"

    since = await latest_seq()

    async with websockets.connect(
        f"{base}&since={since}",
        origin=origin
    ) as ws:

        last_seq = await receive_ball(ws)
        print("Connected. Last sequence:", last_seq)

    print("Disconnected for 12 seconds...")

    await asyncio.sleep(12)

    latest = await latest_seq()

    expected = list(range(last_seq + 1, latest + 1))

    print("Missed sequences:", expected)

    if not expected:
        print("TEST INCONCLUSIVE: No missed deliveries.")
        return

    received = []

    async with websockets.connect(
        f"{base}&since={last_seq}",
        origin=origin
    ) as ws:

        for _ in expected:
            received.append(await receive_ball(ws))

        print("Recovered sequences:", received)

        next_seq = await receive_ball(ws)

        print("Next delivery:", next_seq)

    if received == expected and next_seq == latest + 1:
        print("RECONNECTION TEST PASSED")
    else:
        print("RECONNECTION TEST FAILED")


asyncio.run(main())
