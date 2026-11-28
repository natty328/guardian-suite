# Example 02: resetAppData() and the blocked case

**Status: Unverified -- not yet executed.** Forge has recorded nothing for this file. It was written from the sources in [sources.md](../../sources.md), not by running it.

## What it shows

[reset-app-data.js](reset-app-data.js) has:

- `resetAppData(name)`: wraps `indexedDB.deleteDatabase`. It resolves (never rejects) with `{status: 'deleted'}` on `success`, `{status: 'blocked'}` on `blocked`, or `{status: 'error', name}` on `error` or a thrown exception. Only the error name is returned, never text from a record. `blocked` is a waiting state: the delete still completes once the other connection closes (S2).
- `runScenario()`: five cases showing that a second open connection causes `blocked` unless it closes itself on `versionchange`.

See [note 02](../../docs/02-deletion-and-reset-app-data.md). It deletes one database it created itself; nothing else.

## Inputs

Fresh browser profile. Three throwaway databases (`nexus-example-02-a`, `-b`, `-c`), each with store `savedResults` and one synthetic schema v2 record (codes only; refreshed 2026-11-24, still untested). Cases D and E use fake factories, because a real delete error is hard to trigger on purpose.

| Case | Setup | Expected result |
|---|---|---|
| A | no other connection | `deleted`, database no longer listed |
| B | another connection open, **no** `versionchange` handler | `blocked`; after that connection is closed, the database disappears |
| C | another connection open that closes on `versionchange` | `deleted`, not listed |
| D | fake request that fires `error` (`UnknownError`) | `error` |
| E | fake factory that throws `SecurityError` | `error` |

## Expected output (exact)

```
A no other connection: {"status":"deleted"} listed=false
B open connection, no versionchange handler: {"status":"blocked"} after close gone=true
C open connection closes on versionchange: {"status":"deleted"} listed=false
D simulated request error: {"status":"error","name":"UnknownError"}
E simulated factory throws: {"status":"error","name":"SecurityError"}
```

These are expected values, not observed ones.

## How Forge could verify it

Same approach as example 01: Python static server on loopback, a small page that imports `runScenario` and writes the lines, headless Chrome with a fresh temporary profile. Compare with the block above and confirm no request left loopback. Also record `indexedDB.databases()` before and after, as the baseline check in note 02.

**Requires Natty's approval to run.** This task ran nothing.

## Known gaps

- `indexedDB.databases()` support and the `oldVersion`/delete flow are unconfirmed against fetched sources.
- Case B depends on the browser firing `blocked` while a connection ignores `versionchange`; the timing is untested.
- A real `error` result is simulated only. Real Reset also needs the confirmation step, a user-visible message (Sage) and an inventory check (`docs/storage/inventory.md` not written yet).
- Needs a cipher-review pass before it counts as done.
