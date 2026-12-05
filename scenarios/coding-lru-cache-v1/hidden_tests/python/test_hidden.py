import time
import pytest
from solution import LRUCache


def test_non_positive_capacity_raises_or_noop() -> None:
    with pytest.raises(ValueError):
        LRUCache(0)
    with pytest.raises(ValueError):
        LRUCache(-3)


def test_get_promotes_key_before_eviction() -> None:
    cache = LRUCache(3)
    cache.put(1, 1)
    cache.put(2, 2)
    cache.put(3, 3)
    assert cache.get(1) == 1
    cache.put(4, 4)  # key 2 is least recently used
    assert cache.get(2) == -1
    assert cache.get(1) == 1
    assert cache.get(3) == 3
    assert cache.get(4) == 4


def test_capacity_one_eviction() -> None:
    cache = LRUCache(1)
    cache.put(10, 100)
    cache.put(20, 200)
    assert cache.get(10) == -1
    assert cache.get(20) == 200


def test_large_scale_o1_performance() -> None:
    cache = LRUCache(1000)
    start = time.perf_counter()
    for i in range(25000):
        cache.put(i, i * 2)
        if i % 3 == 0:
            _ = cache.get(i - 500)
    elapsed = time.perf_counter() - start
    assert elapsed < 0.5
