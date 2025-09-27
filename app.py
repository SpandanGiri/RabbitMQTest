from fastapi import FastAPI, Request
from Message import MessageModel
import logging
from pika_client import PikaClient
import asyncio
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

class RApp(FastAPI):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pika_client = PikaClient(self.log_incoming_message)

    @classmethod
    def log_incoming_message(cls, message: dict):
        logger.info('Here we got incoming message %s', message)


@asynccontextmanager
async def lifespan(app: RApp):
    loop = asyncio.get_running_loop()
    task = loop.create_task(app.pika_client.consume(loop))
    yield  # startup complete
    task.cancel()  # shutdown cleanup


r_app = RApp(lifespan=lifespan)


@r_app.post('/send-message')
async def send_message(payload: MessageModel, request: Request):
    request.app.pika_client.send_message(
        {"message": payload.msg}
    )
    return {"status": "ok"}
