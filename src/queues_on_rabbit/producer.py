"""Add one pending job (one phone call) to the queue."""

from job_queue import add_job, connect

if __name__ == "__main__":
    connection, channel = connect()
    job_id = add_job(channel)
    connection.close()
    print(f"Added job {job_id}")
