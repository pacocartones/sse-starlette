import anyio
import pytest

from sse_starlette.sse import EventSourceResponse, SendTimeoutError
from tests.anyio_compat import collapse_excgroups


@pytest.mark.anyio
@pytest.mark.parametrize("send_timeout", [0, -1])
async def test_probe_sendTimeout_notPositive_failsFirstSend(send_timeout):
    sent = []

    async def events():
        yield {"data": "x"}

    async def send(message):
        sent.append(message["type"])

    async def receive():
        await anyio.sleep_forever()

    response = EventSourceResponse(events(), send_timeout=send_timeout, ping=0)
    with pytest.raises(SendTimeoutError):
        with collapse_excgroups():
            await response(
                {"type": "http", "method": "GET", "headers": []}, receive, send
            )
    print("PROBE sent:", sent)
    assert sent == ["http.response.start", "http.response.body"]
