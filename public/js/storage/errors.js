// Storage errors (owner: Nexus). Kept in its own file so db.js and index.js can both import it.
// Messages are fixed text. They never include saved content.

/** @typedef {import('../contracts/storage.js').StorageErrorCode} StorageErrorCode */

export class StorageError extends Error {
  /**
   * @param {StorageErrorCode} code
   * @param {string} message
   */
  constructor(code, message) {
    super(message);
    this.name = 'StorageError';
    this.code = code;
  }
}

/**
 * Turn any thrown value (usually a DOMException) into a StorageError.
 * NOTE: a DOMException named "NotFoundError" (for example a missing object store) is a damaged
 * database, so it maps to UNKNOWN. The contract's NOT_FOUND is only for an id that does not exist.
 * @param {unknown} err
 * @returns {StorageError}
 */
export function mapError(err) {
  if (err instanceof StorageError) return err;
  const name = err && typeof err === 'object' && 'name' in err ? String(err.name) : '';
  const legacyQuota = err && typeof err === 'object' && err.code === 22;
  if (name === 'QuotaExceededError' || name === 'NS_ERROR_DOM_QUOTA_REACHED' || legacyQuota) {
    return new StorageError('QUOTA', 'The browser has no storage space left for this app.');
  }
  if (name === 'AbortError') {
    return new StorageError('ABORTED', 'The storage operation was cancelled before it finished.');
  }
  if (name === 'SecurityError' || name === 'InvalidStateError' || name === 'NotSupportedError') {
    return new StorageError('UNSUPPORTED', 'This browser does not allow the app to use local storage here.');
  }
  if (name === 'VersionError') {
    return new StorageError('UNKNOWN', 'The saved-results database was created by a newer version of the app.');
  }
  if (name === 'NotFoundError') {
    return new StorageError('UNKNOWN', 'The saved-results database looks damaged. Resetting app data may fix it.');
  }
  return new StorageError('UNKNOWN', 'An unexpected storage error occurred.');
}
