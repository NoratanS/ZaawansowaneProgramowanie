"""A job queue held in RabbitMQ, shared by producers and consumers.

A job's status is where its message is in RabbitMQ:

- ``pending``: queued, waiting for a consumer ("Ready" in the management UI)
- ``in_progress``: delivered to a consumer, not acknowledged yet ("Unacked")
- ``done``: acknowledged by the consumer, so RabbitMQ deletes it

RabbitMQ delivers each message to one consumer only, so two consumers never
take the same job. ``prefetch_count=1`` gives a consumer one job at a time. If
a consumer dies mid-job, its unacknowledged job goes back to ``pending``.
"""

import json
import os
import uuid
from datetime import datetime

import pika

RABBIT_HOST = os.environ.get("RABBIT_HOST", "localhost")
QUEUE = "phone_calls"

PENDING = "pending"
IN_PROGRESS = "in_progress"
DONE = "done"


def connect(queue=QUEUE, host=RABBIT_HOST):
    connection = pika.BlockingConnection(pika.ConnectionParameters(host))
    channel = connection.channel()
    # durable: the queue survives a RabbitMQ restart
    channel.queue_declare(queue=queue, durable=True)
    # confirms: basic_publish waits until RabbitMQ has stored the job
    channel.confirm_delivery()
    return connection, channel


def add_job(channel, queue=QUEUE):
    """Queue one pending job and return its id."""
    job = {"id": uuid.uuid4().hex[:8], "created_at": _now()}
    channel.basic_publish(
        exchange="",
        routing_key=queue,
        body=json.dumps(job),
        # persistent: the job survives a RabbitMQ restart
        properties=pika.BasicProperties(
            delivery_mode=pika.DeliveryMode.Persistent, message_id=job["id"]
        ),
    )
    return job["id"]


def consume(channel, work, queue=QUEUE):
    """Call ``work(job)`` for each job, one at a time, until stopped.

    The job is acknowledged (``done``) only after ``work`` returns, so a job
    whose consumer crashes is not lost.
    """

    def on_message(ch, method, properties, body):
        work(json.loads(body))
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=queue, on_message_callback=on_message)
    channel.start_consuming()


def _now():
    return datetime.now().isoformat(timespec="seconds")
