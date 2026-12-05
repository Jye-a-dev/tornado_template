import asyncio
import contextlib
import signal

from app import create_app
from common.utils.logger import logger
from config.env import env


async def serve() -> None:
    """Start the Tornado HTTP server on the asyncio event loop and handle graceful shutdown."""
    application = create_app()
    application.listen(env.PORT, address="0.0.0.0")
    logger.info(
        "Server started on http://0.0.0.0:%d (env=%s, docs=%s)",
        env.PORT,
        env.APP_ENV,
        env.SWAGGER_PATH,
    )

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            # Windows ProactorEventLoop does not support add_signal_handler
            signal.signal(sig, lambda *_args: stop_event.set())

    try:
        await stop_event.wait()
    except (KeyboardInterrupt, asyncio.CancelledError):
        pass
    finally:
        logger.info("Shutting down server gracefully...")


def main() -> None:
    """Application entrypoint."""
    with contextlib.suppress(KeyboardInterrupt):
        asyncio.run(serve())


if __name__ == "__main__":
    main()
