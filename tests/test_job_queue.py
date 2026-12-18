"""Needs RabbitMQ on localhost:5672 (``docker compose up -d`` in
``src/queues_on_rabbit``); skipped otherwise."""

import uuid

import pika
import pytest

from job_queue import add_job, connect, consume


def _rabbit_running():
    try:
        pika.BlockingConnection(pika.ConnectionParameters("localhost")).close()
    except pika.exceptions.AMQPConnectionError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _rabbit_running(), reason="RabbitMQ is not running")


@pytest.fixture
def queue():
    name = f"test-{uuid.uuid4().hex}"
    connection, channel = connect(name)
    yield name, channel
    channel.queue_delete(name)
    connection.close()


def pending_count(channel, queue):
    return channel.queue_declare(queue, passive=True).method.message_count


def test_add_job_queues_pending_jobs(queue):
    name, channel = queue

    first = add_job(channel, name)
    second = add_job(channel, name)

    assert first != second
    assert pending_count(channel, name) == 2


def test_consume_works_jobs_in_order_and_marks_them_done(queue):
    name, channel = queue
    added = [add_job(channel, name) for _ in range(3)]
    worked = []

    def work(job):
        worked.append(job["id"])
        if len(worked) == len(added):
            channel.connection.add_callback_threadsafe(channel.stop_consuming)

    consume(channel, work, name)

    assert worked == added
    assert pending_count(channel, name) == 0


def test_job_goes_back_to_pending_when_consumer_dies_mid_job(queue):
    name, _ = queue
    connection, channel = connect(name)
    job_id = add_job(channel, name)

    def crash(job):
        raise RuntimeError("consumer died")

    with pytest.raises(RuntimeError):
        consume(channel, crash, name)
    connection.close()

    _, checker = connect(name)
    method, _, body = checker.basic_get(name, auto_ack=True)
    assert method is not None and job_id.encode() in body
