from solution import LRUCache


def test_basic_get_put_and_eviction() -> None:
    cache = LRUCache(2)
    cache.put(1, 10)
    cache.put(2, 20)
    assert cache.get(1) == 10
    cache.put(3, 30)  # evicts key 2
    assert cache.get(2) == -1
    assert cache.get(3) == 30


def test_update_existing_key_refreshes_recency() -> None:
    cache = LRUCache(2)
    cache.put(1, 10)
    cache.put(2, 20)
    cache.put(1, 100)
    cache.put(3, 30)  # evicts key 2, keeps updated key 1
    assert cache.get(1) == 100
    assert cache.get(2) == -1
