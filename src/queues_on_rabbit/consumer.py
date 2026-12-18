"""Wait for jobs forever and work through them one at a time."""

import os
import time

from job_queue import DONE, IN_PROGRESS, connect, consume

JOB_DURATION = 30  # seconds one job takes


def main():
    name = f"consumer-{os.getpid()}"
    connection, channel = connect()
    print(f"{name} started")

    def work(job):
        print(f"{name}: job {job['id']} {IN_PROGRESS}")
        time.sleep(JOB_DURATION)
        print(f"{name}: job {job['id']} {DONE}")

    try:
        consume(channel, work)
    except KeyboardInterrupt:
        connection.close()


if __name__ == "__main__":
    main()
