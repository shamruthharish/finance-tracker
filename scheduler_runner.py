
import logging
import signal
from threading import Event

from app import create_app
from app.tasks.scheduler import start_scheduler, scheduler
from config import ProductionConfig


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)

logger = logging.getLogger(__name__)

shutdown_event = Event()


def shutdown_handler(signum, frame):
    logger.info("Scheduler shutdown signal received.")
    shutdown_event.set()


def main():
    signal.signal(signal.SIGTERM, shutdown_handler)
    signal.signal(signal.SIGINT, shutdown_handler)

    app = create_app(ProductionConfig)

    start_scheduler(app)

    logger.info("Dedicated scheduler process is running.")

    try:
        shutdown_event.wait()
    finally:
        if scheduler.running:
            scheduler.shutdown(wait=True)

        logger.info("Dedicated scheduler process stopped.")


if __name__ == "__main__":
    main()
