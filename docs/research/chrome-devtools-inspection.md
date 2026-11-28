# Research note: Chrome DevTools for inspecting storage and network

Author: Quill. Date: 2026-11-24. Type: research note, not test evidence. Describes how a person can look at the app. It records no result.

## Question

Which DevTools features let a reviewer see saved IndexedDB data and the requests a page makes?

## Method

Two official Chrome DevTools pages were read with the fetch tool (summaries, not raw text), so claims are marked **[UNCONFIRMED]**. A third page (`/docs/devtools/application/storage`) returned HTTP 404 and was not used. No project data was put in any request.

## Findings (what the sources say)

### IndexedDB in the Application panel [D1]

- Open the Application tab, expand IndexedDB, and pick a database, object store or index. A database shows its origin and version. An object store lists its key-value pairs and entry count.
- The panel cannot edit keys or values. A DevTools Snippet (JavaScript) is the suggested way to change data.
- Delete options: one entry (Delete Selected), all entries in a store (Clear object store), a whole database (Delete database), or all IndexedDB data for the site (Clear storage pane, then Clear site data).
- The view does not update live. Use Refresh on a store or Refresh database.
- Databases from third-party iframes are not shown.

### Network panel [D2]

- Open DevTools, then the Network tab. Logging happens only while DevTools is open, so reload the page to fill the log.
- Useful columns: Status, Type, Initiator, Size, Time. The Domain column can be enabled from the log header's context menu.
- The filter box accepts text, negative matches, and `domain:hostname` to show one domain.
- "Empty Cache And Hard Reload" forces requests to the network, and only while DevTools is open.
- A Throttling drop-down simulates slower connections.

## Why this matters here

- This is what the academic checklist means by "IndexedDB visible in DevTools" (see [docs/assignment/requirements-checklist.md](../assignment/requirements-checklist.md)). No recorded Forge evidence of such a manual inspection exists yet.
- The Network panel can show other domains by eye. It is **not** a replacement for Forge's automated fail-on-third-party-request test (method and gaps: [network-monitoring-method.md](network-monitoring-method.md)). A person watching the panel can miss requests made before DevTools was open.
- Nothing here supports a privacy claim.

## Unresolved

- Exact menu wording can change between Chrome versions. The pages show no version, and the Chrome version a reader uses was not recorded.
- Service worker, cache storage and local storage inspection were not read.

## Sources

| ID | Title | URL | Version | Date checked | Confidence |
|---|---|---|---|---|---|
| D1 | Chrome for Developers, "View and edit IndexedDB data" (DevTools) | `https://developer.chrome.com/docs/devtools/storage/indexeddb` | no version or date shown on the page | 2026-11-24 | Summary only **[UNCONFIRMED]** |
| D2 | Chrome for Developers, "Inspect network activity" (DevTools) | `https://developer.chrome.com/docs/devtools/network` | no version or date shown on the page | 2026-11-24 | Summary only **[UNCONFIRMED]** |

The page titles above are descriptive names; the fetch did not return the exact page titles.
