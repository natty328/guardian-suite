// Contracts for storage, schema v2 (owner: Nexus). Types only.
// Design: docs/storage/schema-v2-proposal.md (approved by Natty 2026-11-24).
// No screenshot, thumbnail, OCR text, QR content, link, filename or evidence text is ever stored.
// Saving is explicit; nothing is saved automatically.

/**
 * A stored assessment: exactly these 10 keys, nothing else. Unknown keys are rejected (INVALID_RECORD).
 * @typedef {Object} SavedAssessment
 * @property {string} id               crypto.randomUUID() (lowercase) or 32 hex characters. Assigned by storage.
 * @property {string} scannedAt        UTC ISO 8601 from Date.toISOString(), the moment analysis completed. Passed in by the caller.
 * @property {'strong'|'closer'|'none'|'unable'} assessmentState  Code for the engine state (assessment.state).
 * @property {'S1'|'S2'|'S3'|'S4'|'S5'|'S6'|'S7'|'W1'|'N1'|'U1'|'U2'|'U3'} summaryCode  The engine's assessment.rule. Key into the fixed descriptions.
 * @property {string[]} findingIds     0 to 25 unique, sorted rule ids from the 25-id allow-list (schema.js FINDING_IDS).
 * @property {2} schemaVersion         Always 2.
 * @property {'none'|'undecoded'|'unexamined'|'examined'} qr  QR status (assessment.qr). Says nothing about QR content.
 * @property {'payment'|'authenticator'|'unsupported'|null} qrKind  Non-null only for qr 'unexamined' or 'undecoded'.
 * @property {string[]} caveatCodes    0 to 5 unique, sorted codes: LANG_UNCONFIRMED PARTIAL_READ LOW_CONFIDENCE TRUNCATED ADDRESS_UNREADABLE.
 * @property {string} appVersion       One of the approved app versions ('0.0.0-skeleton', '0.1.0'). Storage enforces only this allow-list;
 *                                     the caller (the app) is responsible for passing its actual current APP_VERSION.
 */

/**
 * Metadata the caller passes to save() together with the analysis result.
 * @typedef {Object} SaveMeta
 * @property {string} scannedAt   The time analysis completed: `new Date().toISOString()` taken right after analyze() returns
 *                                (not when the user presses Save). Validated; never defaulted. A bad value gives INVALID_RECORD.
 * @property {string} appVersion  The app's actual current APP_VERSION. Storage only checks that it is on the approved list;
 *                                it cannot tell whether it is the app's real version, so the caller must pass the true one.
 */

/**
 * Result of list().
 * @typedef {Object} SavedList
 * @property {SavedAssessment[]} items  Readable records, newest first by scannedAt.
 * @property {number} skipped           Stored records that failed validation and were left out. No content from them is returned.
 */

/**
 * Fixed, approved text for a record (from describeSaved). Plain strings: render with textContent only.
 * @typedef {Object} SavedDescription
 * @property {string} stateLabel
 * @property {string} summary
 * @property {string[]} notes        Strong disclaimer (strong) or official-channel sentence (unable); else empty.
 * @property {string[]} qrLines      QR status line, plus the QR disclaimer for undecoded and unexamined; empty for qr 'none'.
 * @property {string[]} caveats
 * @property {string[]} findings     One approved description per findingIds entry, same order.
 * @property {string} limitationsNote
 */

/**
 * @typedef {'UNSUPPORTED'|'BLOCKED'|'QUOTA'|'NOT_FOUND'|'ABORTED'|'INVALID_RECORD'|'UNKNOWN'} StorageErrorCode
 * INVALID_RECORD: a record to save failed the whitelist or shape checks (or an appearance value was not allowed). Nothing was stored.
 * BLOCKED: opening, upgrading or deleting the database is blocked, for example another tab holds it open.
 *          A queued Reset stays pending in the browser. The UI must show a clear message and never say "deleted".
 * ABORTED: the operation was cancelled or the v1 to v2 upgrade was rolled back (old data is unchanged).
 */

export {};
