"""In-memory idempotency store for transaction processing."""


class IdempotencyStore:
    """Track transaction IDs that have been successfully processed."""

    def __init__(self) -> None:
        self._processed_ids: set[str] = set()

    def is_processed(self, transaction_id: str) -> bool:
        """Check whether a transaction has already been processed."""

        return transaction_id in self._processed_ids

    def mark_processed(self, transaction_id: str) -> None:
        """Mark a transaction as successfully processed."""

        self._processed_ids.add(transaction_id)