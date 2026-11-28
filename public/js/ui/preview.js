// Image preview with an explicit object URL lifecycle (owner: Sage; rules from Nexus).
// At most ONE object URL exists at a time. It is revoked on replace, on clear, when the image fails to load, when results
// are shown, and when the page is left. The same URL feeds every <img> registered here (the Preview and Processing thumbnails).

/**
 * @param {{imgs: HTMLImageElement[], onLoad?: (info:{width:number,height:number}) => void, onError?: () => void}} opts
 */
export function createPreview({ imgs, onLoad, onError }) {
  let url = null;
  let gen = 0;

  function revoke() {
    for (const img of imgs) img.removeAttribute('src');
    if (url) {
      URL.revokeObjectURL(url);
      url = null;
    }
  }

  const first = imgs[0];
  first.addEventListener('load', () => {
    if (onLoad && url) onLoad({ width: first.naturalWidth, height: first.naturalHeight });
  });
  first.addEventListener('error', () => {
    if (!url) return; // an src removed on purpose is not an error
    revoke();
    if (onError) onError();
  });

  return {
    /** @param {Blob} file  @param {string} alt */
    show(file, alt) {
      revoke();
      gen += 1;
      url = URL.createObjectURL(file);
      for (const img of imgs) { img.alt = alt; img.src = url; }
    },
    /** Revoke the URL and empty every image. Safe to call repeatedly. */
    clear() {
      revoke();
      for (const img of imgs) img.alt = '';
    },
    /** For checks only. */
    hasUrl() { return url !== null; },
    generation() { return gen; },
  };
}
