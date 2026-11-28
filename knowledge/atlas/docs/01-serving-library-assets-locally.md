# Note 01: serving library assets locally

Owner: Atlas. Date: 2026-11-21. Status: **Unverified**. Source IDs (R1 and so on) are in [sources.md](../sources.md). "Our runs" means Forge's recorded runs in [the evidence file](../../../docs/status/2026-11-21-opencv-feasibility-evidence.md): one machine, headless Chrome 157, throwaway harness.

## 1. Why a CDN default counts as network behavior

Tesseract.js loads its worker, WASM core and language data from a CDN unless told otherwise (R5; ADR-0001). A request to a CDN is an external request, which CLAUDE.md says needs Natty's approval. So the default is not an option, even though it "just works". The same goes for `https://docs.opencv.org/.../opencv.js`: the OpenCV candidate was fetched from there once for research (R9) and must never be loaded from there at runtime (ADR-0002).

## 2. What "local" means

- **OpenCV.js:** copy one pinned file into the site (for example `vendor/opencv.js`) and have the worker `importScripts` it by a relative path (ADR-0002; example 01). The file is not in the repo yet; whether it is acceptable at all is ADR-0002's open question (provenance, licence, size).
- **Tesseract.js:** set `workerPath`, `corePath` (a directory that holds all four core files) and `langPath` (files fetched as `langPath + langCode + '.traineddata.gz'`) to same-origin paths (R5). Keep `cacheMethod: 'none'` and `workerBlobURL: false` as ADR-0001 records, so nothing is written to IndexedDB and no `blob:` worker URL is needed. Exact files and versions are not chosen: that needs Natty's approval to install or vendor (ADR-0001 open question, owner Atlas).
- If an asset cannot be bundled, stop and escalate; do not fall back to a remote URL.

## 3. Single-file or separate `.wasm`

- The candidate OpenCV.js is a **single file**: the Wasm is base64-embedded, which is why it is 15,855,937 bytes (R9; ADR-0002). R2 shows the JS build can append `-s SINGLE_FILE=1`; whether the candidate was built that way is not known.
- Single file: one request, no MIME-type dependency, and under the worker policy `connect-src 'none'` it should need no fetch (ADR-0002 test 6 checks this; **untested**). Cost: about one third larger than raw Wasm (base64 overhead, general knowledge) and no separate caching of the Wasm.
- Separate `.wasm`: smaller transfer and can be compressed and cached on its own, but the loader must `fetch` it, so the worker would need `connect-src 'self'` and the server must send `application/wasm` (general knowledge, **unsourced**). That loosens ADR-0002's mandatory design (`connect-src 'none'`), so it needs Cipher's decision first.
- Tesseract's core is already separate files (R5). Their MIME types and headers need the same checks.

## 4. Size and lazy loading

- Size: 15.86 MB for OpenCV.js alone (ADR-0002 open question 4: is that first load acceptable?). Tesseract core and English data sizes are unverified (ADR-0001). No new size was measured here.
- Lazy loading idea (a proposal, not built): do not fetch OpenCV.js or Tesseract on page load. Create the worker only when the user picks an image, show a "preparing" state, and reuse the worker afterwards. Then the landing page stays light and a person who never analyzes anything never downloads 15 MB.
- Init time in our runs was about 162 to 173 ms after the file was on the page (ADR-0001 note via Vera's note 01), measured once on one machine: not a general number. Download time is separate and was not measured.
- Keep the page responsive: all decoding and OpenCV work stays in the worker; give init a timeout (example 01) so a failed load shows a clear message instead of hanging.

## 5. Offline notes (all untested)

Once cached by the browser, local assets might load without a connection; no test shows this. First visit needs a connection to reach the site. Service workers and caching are not designed or approved. Do not promise offline support until Forge verifies it.
