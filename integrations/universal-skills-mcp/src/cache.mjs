export function createCache({ now = Date.now, ttl = 300_000, maxEntries = 100 } = {}) {
  const values = new Map();
  const pending = new Map();

  function get(key) {
    const entry = values.get(key);
    if (entry && entry.expiresAt > now()) return entry.value;
    if (entry) values.delete(key);
    return undefined;
  }

  function set(key, value) {
    values.set(key, { value, expiresAt: now() + ttl });
    if (values.size > maxEntries) values.delete(values.keys().next().value);
  }

  function getPending(key) {
    return pending.get(key);
  }

  function setPending(key, promise) {
    pending.set(key, promise);
  }

  function clearPending(key, promise) {
    if (pending.get(key) === promise) pending.delete(key);
  }

  function clear() {
    values.clear();
    pending.clear();
  }

  return Object.freeze({ get, set, getPending, setPending, clearPending, clear });
}
