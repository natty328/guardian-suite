// Upload helpers (owner: Sage): file validation and drag-and-drop wiring.
// The native file input is always the primary control. The drop zone is only an extra (WCAG 2.5.7).

/**
 * PROVISIONAL, NOT DECIDED. ADR-0001 leaves file size limits and accepted types open (owners: Vera, Atlas).
 * Natty must confirm or change these values. This is the single place the UI reads them from: the input's `accept`
 * attribute, the on-screen "Supported" line and every rejection message are all generated from it, so the page can
 * never say one thing and enforce another.
 */
export const PROVISIONAL_UPLOAD_LIMITS = Object.freeze({
  maxBytes: 10 * 1024 * 1024,
  acceptedTypes: Object.freeze([
    Object.freeze({ mime: 'image/png', label: 'PNG' }),
    Object.freeze({ mime: 'image/jpeg', label: 'JPEG' }),
    Object.freeze({ mime: 'image/webp', label: 'WebP' }),
  ]),
});

export function formatBytes(bytes) {
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(bytes % (1024 * 1024) === 0 ? 0 : 1)} MB`;
  if (bytes >= 1024) return `${Math.round(bytes / 1024)} KB`;
  return `${bytes} bytes`;
}

export function acceptAttribute() {
  return PROVISIONAL_UPLOAD_LIMITS.acceptedTypes.map((t) => t.mime).join(',');
}

/** "PNG, JPEG or WebP" */
export function typeList() {
  const labels = PROVISIONAL_UPLOAD_LIMITS.acceptedTypes.map((t) => t.label);
  return labels.length > 1 ? `${labels.slice(0, -1).join(', ')} or ${labels[labels.length - 1]}` : labels.join('');
}

/** For the "Supported: ..." line: "PNG, JPEG, WebP" */
export function typeLabels() {
  return PROVISIONAL_UPLOAD_LIMITS.acceptedTypes.map((t) => t.label).join(', ');
}

export function limitText() {
  return formatBytes(PROVISIONAL_UPLOAD_LIMITS.maxBytes);
}

/**
 * Validate what the person chose or dropped. Messages are Wren's (03 section 5).
 * More than one file: none is accepted.
 * @param {ArrayLike<File>} files
 * @returns {{ok:true, file:File} | {ok:false, code:string, message:string}}
 */
export function validateFiles(files) {
  const { maxBytes, acceptedTypes } = PROVISIONAL_UPLOAD_LIMITS;
  if (!files || files.length === 0) return { ok: false, code: 'NONE', message: '' };
  if (files.length > 1) return { ok: false, code: 'MULTIPLE', message: 'Please choose one image at a time.' };
  const file = files[0];
  if (file.size === 0) return { ok: false, code: 'EMPTY', message: 'That file is empty. Please choose a different image.' };
  if (!acceptedTypes.some((t) => t.mime === file.type)) {
    return { ok: false, code: 'BAD_FILE_TYPE', message: `That file isn't a type we can check. Please choose ${typeList()}.` };
  }
  if (file.size > maxBytes) {
    return { ok: false, code: 'FILE_TOO_LARGE', message: `That image is larger than ${limitText()}. Try a smaller screenshot.` };
  }
  return { ok: true, file };
}

export const CANNOT_OPEN_MESSAGE = "We couldn't open that image. It may be damaged. Please choose a different one.";

const hasFiles = (event) => Array.from((event.dataTransfer && event.dataTransfer.types) || []).includes('Files');

/**
 * Drag and drop onto `zone`. Dropping elsewhere on the page is ignored (instead of the browser navigating away to the file).
 * @param {HTMLElement} zone
 * @param {(files: FileList) => void} onFiles
 * @param {(over: boolean) => void} [onOver]  called when the drag enters or leaves, so the zone text can change
 */
export function setupDropZone(zone, onFiles, onOver) {
  const setOver = (on) => { zone.classList.toggle('is-dragover', on); if (onOver) onOver(on); };

  zone.addEventListener('dragenter', (e) => { if (hasFiles(e)) { e.preventDefault(); setOver(true); } });
  zone.addEventListener('dragover', (e) => {
    if (!hasFiles(e)) return;
    e.preventDefault();
    e.dataTransfer.dropEffect = 'copy';
    setOver(true);
  });
  zone.addEventListener('dragleave', (e) => { if (!zone.contains(e.relatedTarget)) setOver(false); });
  zone.addEventListener('drop', (e) => {
    e.preventDefault();
    setOver(false);
    const files = e.dataTransfer && e.dataTransfer.files;
    if (files && files.length > 0) onFiles(files);
  });

  window.addEventListener('dragover', (e) => { if (hasFiles(e)) e.preventDefault(); });
  window.addEventListener('drop', (e) => { if (hasFiles(e)) e.preventDefault(); });
}
