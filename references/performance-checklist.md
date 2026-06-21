# Performance Checklist

Load this when the change touches hot paths, data access, or large inputs. Flag
performance issues only when they matter at realistic scale — note the assumed
input size with each finding.

## Data access

- **N+1 queries:** a query inside a loop over results. Batch / join / eager-load.
- **Missing pagination:** endpoints/queries returning unbounded result sets.
- **Over-fetching:** `SELECT *` or loading full objects when only an id is used.
- **Missing index:** filtering/sorting on an unindexed column at scale.

## Compute & memory

- **Accidental O(n²):** nested loops over the same large collection; repeated
  `list.index`/`in` on a list where a `set`/`dict` belongs.
- **Unbounded memory:** reading a whole file/response into memory when streaming
  works; growing caches with no eviction.
- **Repeated work:** recomputing inside a loop something that's loop-invariant;
  no memoization for expensive pure calls on hot paths.

## I/O & concurrency

- **Blocking I/O on a hot/async path:** sync network/disk call inside an event
  loop or request handler that should be async.
- **Chatty I/O:** many small requests where one batched call works.
- **Connection handling:** connections/clients created per call instead of pooled.

## Reviewer guidance

- Prefer correctness and clarity first; only push back on performance with a
  concrete scenario ("at 10k rows this becomes a full scan per request").
- Don't recommend micro-optimizations that hurt readability for no measurable win.
