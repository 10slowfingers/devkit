# Reference Solution — `coding-lru-cache-v1`

*(Only readable by `services/grader`; never injected into persona prompts.)*

- **Optimal Approach:** Hash map (`key -> Node`) combined with a doubly linked list using dummy `head` and `tail` sentinel nodes.
- **Complexity:** `get` and `put` run in strict `O(1)` time and `O(capacity)` space.
- **Key Edge Cases:**
  1. Reject `capacity <= 0` with `ValueError` in constructor (or explicitly clarify behavior before coding).
  2. Updating an existing key's value must also move its node to the MRU position without evicting another entry.
  3. Removing the LRU node must delete its key from the hash map as well as unlink it from the list.
  4. Capacity of `1` must handle consecutive `put` operations cleanly without dangling `head`/`tail` pointers.
