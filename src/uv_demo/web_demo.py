import time
from threading import Thread

import requests
import uvicorn
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def index() -> dict[str, str]:
    return {"message": "uv-demo"}


def fetch_local_api() -> dict[str, str]:
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=0,
        log_level="warning",
        access_log=False,
    )
    sock = config.bind_socket()
    port = sock.getsockname()[1]
    server = uvicorn.Server(config)
    thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 5
        while not server.started:
            if time.monotonic() >= deadline:
                raise TimeoutError("uvicorn did not start")
            time.sleep(0.05)
        response = requests.get(f"http://127.0.0.1:{port}/", timeout=5)
        response.raise_for_status()
        return response.json()
    finally:
        server.should_exit = True
        thread.join(timeout=5)