import asyncio
import logging

from agent_platform.worker.bootstrap import build_worker


async def main() -> None:
    logging.basicConfig(level=logging.INFO)

    worker = await build_worker()
    try:
        await worker.run()
    finally:
        await worker.close()


def cli() -> None:
    """Synchronous console-script entry point."""
    asyncio.run(main())


if __name__ == "__main__":
    cli()
