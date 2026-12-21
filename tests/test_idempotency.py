from ingestion.idempotency import IdempotencyStore


def test_new_transaction_is_not_duplicate():
    store = IdempotencyStore()

    assert store.is_processed("TXN-001") is False


def test_marked_transaction_is_duplicate():
    store = IdempotencyStore()

    store.mark_processed("TXN-001")

    assert store.is_processed("TXN-001") is True


def test_different_transactions_are_tracked_separately():
    store = IdempotencyStore()

    store.mark_processed("TXN-001")

    assert store.is_processed("TXN-001") is True
    assert store.is_processed("TXN-002") is False