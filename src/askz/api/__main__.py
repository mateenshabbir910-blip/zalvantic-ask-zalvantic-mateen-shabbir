"""Run the API with ``python -m askz.api``."""

import os


def main():
    import uvicorn

    from askz.api.main import create_app

    host = os.getenv("ASKZ_HOST", "127.0.0.1")

    try:
        port = int(os.getenv("ASKZ_PORT", "8000"))
    except ValueError as exc:
        raise SystemExit("ASKZ_PORT must be an integer") from exc

    uvicorn.run(
        create_app(),
        host=host,
        port=port,
        log_level=os.getenv("ASKZ_LOG_LEVEL", "info"),
    )


if __name__ == "__main__":
    main()
