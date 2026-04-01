"""
InteriorScience AI Worker — BullMQ job processor.

Listens on 'segmentation' and 'visualization' queues.
Actual model loading and inference implemented in Task-009 and Task-010.
"""

import asyncio
import signal
import logging
from bullmq import Worker
from config import config

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger('ai-worker')

running = True


def handle_shutdown(signum, frame):
    global running
    logger.info('Shutdown signal received, finishing current job...')
    running = False


async def process_segmentation(job, token):
    """Process a segmentation job. Implemented in Task-009."""
    logger.info(f'Segmentation job {job.id} received (placeholder)')
    # Actual SAM inference logic added in Task-009
    return {'status': 'placeholder', 'jobId': job.id}


async def process_visualization(job, token):
    """Process a visualization job. Implemented in Task-010."""
    logger.info(f'Visualization job {job.id} received (placeholder)')
    # Actual SD + ControlNet inference logic added in Task-010
    return {'status': 'placeholder', 'jobId': job.id}


async def main():
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    logger.info(f'Connecting to Redis at {config.REDIS_URL}')

    seg_worker = Worker(
        'segmentation',
        process_segmentation,
        {'connection': config.REDIS_URL},
    )

    viz_worker = Worker(
        'visualization',
        process_visualization,
        {'connection': config.REDIS_URL},
    )

    logger.info('AI Worker started — listening on segmentation + visualization queues')

    while running:
        await asyncio.sleep(1)

    await seg_worker.close()
    await viz_worker.close()
    logger.info('AI Worker shut down cleanly')


if __name__ == '__main__':
    asyncio.run(main())
