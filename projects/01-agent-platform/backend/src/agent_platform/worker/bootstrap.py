"""Worker bootstrap guard.

The worker cannot safely start until its PostgreSQL outbox repository,
execution unit of work, runtime dispatcher, and trace writer share a complete
composition root. Failing fast is safer than silently processing from a
process-local SQLite database.
"""


async def build_worker():
    raise RuntimeError(
        "Agent Platform worker is not operational in this MVP1 archive. "
        "The PostgreSQL worker composition root is incomplete; see docs/REVIEW.md."
    )
