import json
import logging

import pika

from app.config import settings

logger = logging.getLogger(__name__)


class RabbitMQProducer:
    def __init__(self):
        self.connection_params = pika.URLParameters(settings.RABBITMQ_URL)

    def publish_event(self, routing_key: str, message: dict) -> None:
        connection = pika.BlockingConnection(self.connection_params)
        try:
            channel = connection.channel()
            channel.exchange_declare(
                exchange=settings.RABBITMQ_EXCHANGE,
                exchange_type="topic",
                durable=True,
            )
            channel.basic_publish(
                exchange=settings.RABBITMQ_EXCHANGE,
                routing_key=routing_key,
                body=json.dumps(message, default=str),
                properties=pika.BasicProperties(delivery_mode=2),
            )
            logger.info("Evento publicado no RabbitMQ: %s", routing_key)
        finally:
            connection.close()
