# Third-party runtime files

This folder holds the third-party libraries and data that ScamShield uses to read screenshots in the browser. The application is configured to load its OpenCV.js and Tesseract.js runtime assets from locally hosted files rather than a CDN. Runtime network behavior is evaluated separately.

Licence texts and notices for everything listed here: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md). Some licence questions are still open; they are listed in that file under "Open items".

## Components

| Name | Version | Official source | Licence |
|---|---|---|---|
| OpenCV.js | 5.1.0 | https://github.com/opencv/opencv/releases/download/5.1.0/opencv-5.1.0-docs.zip, member `js/bin/opencv.js` | Apache-2.0; bundled components listed in the notices |
| tesseract.js | 7.0.0 | https://registry.npmjs.org/tesseract.js/-/tesseract.js-7.0.0.tgz (`dist/`) | Apache-2.0; bundled libraries listed in the notices |
| tesseract.js-core | 7.0.0 | https://registry.npmjs.org/tesseract.js-core/-/tesseract.js-core-7.0.0.tgz | Apache-2.0; bundled components listed in the notices |
| Tesseract English language data `eng.traineddata` | tesseract-ocr/tessdata tag `4.1.0` | https://raw.githubusercontent.com/tesseract-ocr/tessdata/4.0.0/eng.traineddata (same file as at tag `4.1.0`) | Apache-2.0 |

The source URLs are where the files were obtained. The application does not load anything from them.

## Files

| Served path | Source | Size (bytes) | SHA-256 |
|---|---|---|---|
| `/vendor/opencv/opencv.js` | OpenCV 5.1.0 release docs zip, `js/bin/opencv.js` | 15855937 | `efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64` |
| `/vendor/tesseract/tesseract.min.js` | tesseract.js 7.0.0 `dist/` | 62961 | `000c27d9cd0def655f77b36c72a389c0ab13793aa31cb4d7aab56d09c0afbc7e` |
| `/workers/tesseract/worker.min.js` | tesseract.js 7.0.0 `dist/`, unmodified | 111307 | `576b7df7e3393e137e51849357c9adb53fe7ac1bb69bfa06cf3d61520f182c6d` |
| `/vendor/tesseract/core/tesseract-core-lstm.wasm.js` | tesseract.js-core 7.0.0 | 3896484 | `eef5f8b2f8e20e150680b20adaec4a60babafee3adbe8a94583c81fee46e8680` |
| `/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js` | tesseract.js-core 7.0.0 | 3905767 | `861a536cf9ef8e63cb644d57bab39c388f37f7d6b6f60024b741c5f6b39a59b3` |
| `/vendor/tesseract/core/tesseract-core-simd-lstm.wasm.js` | tesseract.js-core 7.0.0 | 3899472 | `c58b46a4c796c0b8afccf77591d5b875b6896b45d402bbce8caa6f5362447b38` |
| `/vendor/tesseract/lang/eng.traineddata.gz` | `eng.traineddata` above, compressed with `gzip -n -9`, content unchanged | 10838384 | `297449154c1f7e6f585e1ba477adb5324289209a49fccd198714c99765cd6b18` |

The uncompressed `eng.traineddata` has SHA-256 `daa0c97d651c19fba3b25e81317cd697e9908c8208090c94c3905381c23fc047` (23,466,654 bytes). The OpenCV.js file and the three Tesseract core files contain their WebAssembly embedded as base64; no separate `.wasm` file is requested.

A matching hash shows that a file is the same as the one the official source publishes. It does not show that the contents have been audited. These are prebuilt files from their upstream projects and were not rebuilt for this project.
