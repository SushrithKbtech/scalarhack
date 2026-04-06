from __future__ import annotations

import uvicorn

from api.server import app as api_app

app = api_app


def main(host: str = "0.0.0.0", port: int = 7860):
    uvicorn.run("server.app:app", host=host, port=port)


if __name__ == "__main__":
    main()
