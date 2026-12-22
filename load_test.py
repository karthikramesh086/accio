import asyncio
import json
import time
import websockets

CLIENTS = 50
BALLS = 5

async def client(number, since):

    url = (
        "ws://127.0.0.1:8000/ws"
        f"?matchId=demo&since={since}"
    )

    received = []

    async with websockets.connect(
        url,
        origin="http://127.0.0.1:8000"
    ) as ws:

        async with asyncio.timeout(60):

            while len(received) < BALLS:

                data = json.loads(await ws.recv())

                if data.get("type") == "ball":

                    received.append(
                        (data["seq"], time.monotonic())
                    )

    return received


async def main():

    import os
    import django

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

    since = await latest_seq()

    print(f"Starting {CLIENTS} concurrent clients...")
    print(f"Starting sequence: {since}")

    results = await asyncio.gather(
        *(client(i, since) for i in range(CLIENTS)),
        return_exceptions=True
    )

    successful = [
        r for r in results
        if isinstance(r, list)
    ]

    print("Successful clients:", len(successful))
    print("Failed clients:", CLIENTS - len(successful))

    for result in results:
        if isinstance(result, Exception):
            print("ERROR:", repr(result))

    if successful:

        expected = list(
            range(since + 1, since + BALLS + 1)
        )

        ordered = all(
            [seq for seq, timestamp in r] == expected
            for r in successful
        )

        print("Correct ordered delivery:", ordered)

        spreads = []

        for seq in expected:

            timestamps = [
                timestamp
                for result in successful
                for number, timestamp in result
                if number == seq
            ]

            if timestamps:
                spreads.append(
                    max(timestamps) - min(timestamps)
                )

        spread = max(spreads, default=0)

        print(f"Maximum delivery spread: {spread:.3f}s")

        if (
            len(successful) == CLIENTS
            and ordered
            and spread < 1
        ):
            print("LOAD TEST PASSED")
        else:
            print("LOAD TEST FAILED")


asyncio.run(main())
