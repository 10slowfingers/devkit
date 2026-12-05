import assert from "node:assert/strict";
import test from "node:test";
import { LRUCache } from "./solution.js";

test("basic get, put and eviction", () => {
  const cache = new LRUCache(2);
  cache.put(1, 10);
  cache.put(2, 20);
  assert.equal(cache.get(1), 10);
  cache.put(3, 30);
  assert.equal(cache.get(2), -1);
  assert.equal(cache.get(3), 30);
});
