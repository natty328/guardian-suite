# Tier 1 targeted follow-up: T1-C10 only (2026-11-22)
> Sanitization notice (2026-11-24): personal filesystem paths were replaced with PROJECT_ROOT, USER_HOME, SCRATCH_ROOT or USER. No other change. Log: docs/status/2026-11-24-evidence-sanitization-log.md


Author: Forge. Approved by Natty in chat: T1-B01 assertion fix, T1-C10 harness fix, one rerun of T1-C10 only.
The earlier file `docs/status/2026-11-22-tier1-verification-evidence.md` is unchanged.

## Scope and limits
- Run: T1-C10 only, once. Not run: T1-B01 (its corrected assertion is edited but **UNEXECUTED**), the full Tier 1 suite, every other test.
- The tests dir is untracked in git, so `git diff` has no baseline. The diffs below are written from the exact edits made.
- App changed slightly since Tier 1: Vera's `text()` now returns `''` for non-strings and adds fallback messages; Sage removed two unused step labels. This run is against the current working tree (hashes in the output), not the Tier 1 tree.
- Environment: macOS-26.3-arm64, Chrome/158.0.8127.37 headless (fresh profile, cache disabled), python 3.14.6, git HEAD ff73c0b + uncommitted tree, dev server on 127.0.0.1:8767, no CSP, loopback only. Not the privacy test.

## Diffs (exact)
`tests/mvp_ui_storage_check.py` (T1-B01 / check C2b):
```diff
         r_big = upload("too-big.png")
+        # 2026-11-22: app text is now "This file or image is too large" (messages.js); expectation updated, check otherwise unchanged.
         check("C2b", "Upload: too large (10 MB + 1 byte, .png)",
-              {"FILE_TOO_LARGE shown": "This file is too large" in r_big["msg"] and "FILE_TOO_LARGE" in r_big["msg"],
+              {"FILE_TOO_LARGE shown": "This file or image is too large" in r_big["msg"] and "FILE_TOO_LARGE" in r_big["msg"],
```
`tests/tier1_verification.py`:
```diff
 PREFLIGHT = "--preflight" in sys.argv
+# 2026-11-22 (targeted follow-up): --only=T1-C10[,T1-xxx] runs just the named safe()-wrapped tests; absent = unchanged full batch.
+ONLY = [x for a in sys.argv[1:] if a.startswith("--only=") for x in a[len("--only="):].split(",") if x]
@@ def safe(tid, name, fn):
+    if ONLY and tid not in ONLY:
+        return
     try:
         fn()
@@ c10()
-            lines += [f"own key={d['key']}: type={d['type']} value={d['value']!r}" for d in r["own"]] + [...]
+            # 2026-11-22: JSON drops undefined, so 'value' may be absent for own(); use .get
+            lines += [f"own key={d['key']}: type={d['type']} value={d.get('value')!r}" for d in r["own"]] + [...]
```
Cause of the KeyError: `own()` returning `undefined` is dropped by JSON, so `d['value']` was missing in the output-formatting line. The pass/fail logic of T1-C10 was not changed. The `--only` flag is a minimal selector; the T1-C10 criteria are unchanged.

## Command
```
python3 -I tests/tier1_verification.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" <scratchpad>/c10work 8767 --only=T1-C10
```
Exit code 0.

## Output (real, unedited)
```
ENV: opencv.js SHA-256 (start): efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64
ENV: opencv.js matches expected hash: True | size bytes: 15855937
ENV: tests/fixtures/qr_benign.png sha256 b8f45fad182123148f8f1e6a87b1d80cd03e0eb9d91d5df300b9c3be76c1a36c matches expected: True
ENV: tests/fixtures/qr_hostile.png sha256 ece3770ca57c4f04dd4f11e68195c9b9e9c8c810b3fb266ce63256b1d3ab9846 matches expected: True
ENV: sha256 public/js/extraction/index.js = 2afc18c0d1707aabc7a4c4b1de5af68c4893b4da205a3f5d11b1faaa0bf8c56f
ENV: sha256 public/js/extraction/opencv-worker.js = daa12439f4cbca84dee98e8b0d3b4248659bc0a3c9669d58a3297bdc8ab3fdf4
ENV: sha256 public/js/ui/messages.js = a7ee7af6520db83e041269d399e35004b1b707c1207be9fb469e99d4f4aee0d5
ENV: sha256 public/js/ui/render.js = 9f5b6c570d0cfc483e32181d8e3ddb5fe897600f1d5b238b58c068aaeb6baf51
ENV: sha256 public/js/app.js = 5fb12740f63d837ae6a48fd41a8c1bcc63f794e45ec622a93ee7adef8e615ac1
ENV: sha256 public/js/ui/upload.js = f0d335f2a9d2a05e204db024e710960f03727f71fa0177882314c23678fcad88
ENV: sha256 docs/architecture/extraction-pipeline.md = 398ce9a0d462e36b432eb436426f4ade6c57aff847471a54b80887bf7f03d0ca
ENV: sha256 tests/tier1_verification.py = 98c9b348a4ec96e5226b1faa1721ac25f65cae6373a66c1f301d401d2e693333
ENV: sha256 tests/opencv_local_smoke.py = c4f8406da7746a1b9ed06a8750e5bee9b720cd53e09d02e307a8cc3b632be5e6
ENV: sha256 tests/mvp_ui_storage_check.py = 0896c080840e651d2e7dd2357b6063770cbb564e05cd09d29f5065b5396c7ff1
ENV: sha256 scripts/dev-server.py = db140c1e0e568cae74cdd8d89eb69bc4adb0f1cd79a399610d2c594f5628ab9b
ENV: git HEAD ff73c0b (working tree uncommitted) | macOS-26.3-arm64-arm-64bit-Mach-O | python 3.14.6 | mode=BATCH
ENV: generated fixtures (name, bytes, sha256[:12], note):
ENV:   lowc_uneven_300x200.png 1478 5813483461f0 
ENV:   lowc_even_300x200.png 811 1b9060a183b1 
ENV:   hic_even_600x400.png 1798 6a4105bb79dc 
ENV:   hic_large_1000x700.png 3970 285e54e5d9be 
ENV:   uneven_hic_1000x600.png 3496 b37dbe91b39e 
ENV:   lowc_uneven_1000x700.png 12494 aa267dcdfa72 
ENV:   big_lowc_uneven_2400x1600.png 59134 e5abf53cfdef 
ENV:   tiny_1x1.png 67 a1abfd410973 
ENV:   tiny_8x8.png 140 ef6833e1164f 
ENV:   huge_4000x3000.png 42220 2bce5625d990 
ENV:   corrupt_idat.png 457 2321c3c54018 
ENV:   truncated.png 899 934982310cee 
ENV:   not_an_image.png 37 e56b75e7dfa4 
ENV:   overcap_png_20000x20000.png 45 0bf7a11df88d IHDR claims 20000x20000, empty body
ENV:   overcap_jpeg_20000x20000.jpg 35 6856a8a3a933 SOF0 claims 20000x20000, skeleton
ENV:   overcap_webp_vp8x_20000x20000.webp 30 e88a96239589 VP8X canvas 20000x20000, no bitstream
ENV:   overcap_webp_vp8l_16384x16384.webp 33 4dcaf4d162fd VP8L claims 16384x16384, no bitstream
ENV:   jpeg_apppad_600KB_beyond_limit.jpg 600075 e65cee18e911 10 x 60000 B APP2 before SOF (SOF at ~600 KB, past the 512 KB read)
ENV:   jpeg_apppad_300KB_inside_limit.jpg 300055 8792db1fec2c 5 x 60000 B APP2 before SOF (SOF at ~300 KB)
ENV:   mismatch_png_ihdr8x8_idat600x400.png 1798 5d6cfac9e753 IHDR says 8x8, IDAT holds a 600x400 stream
ENV:   mismatch_webp_vp8x16x16_vp8l4000x3000.webp 75 e8c75fc1350f VP8X canvas 16x16, then a VP8L chunk whose own header claims 4000x3000 (garbage body)
ENV:   mismatch_jpeg_sof8x8_skeleton.jpg 35 baf3b91d85e4 SOF 8x8 skeleton (no real body)
ENV:   trunc_png_4.png 4 0f4636c78f65 valid 600x400 PNG cut at 4 bytes
ENV:   trunc_png_12.png 12 218ad85a233e valid 600x400 PNG cut at 12 bytes
ENV:   trunc_png_20.png 20 65d6fe0fae51 valid 600x400 PNG cut at 20 bytes
ENV:   trunc_png_33.png 33 0cff123d5e59 valid 600x400 PNG cut at 33 bytes
ENV:   trunc_png_half.png 899 934982310cee valid 600x400 PNG cut in half
ENV:   trunc_jpeg_1.jpg 1 a8100ae6aa19 JPEG skeleton (35 B) cut at 1
ENV:   trunc_jpeg_10.jpg 10 45ae70527787 JPEG skeleton (35 B) cut at 10
ENV:   trunc_jpeg_24.jpg 24 87dd69c8b2f6 JPEG skeleton (35 B) cut at 24
ENV:   trunc_jpeg_30.jpg 30 6ad77355ac5d JPEG skeleton (35 B) cut at 30
ENV:   trunc_webp_6.webp 6 41411a8024f2 WebP VP8 skeleton (34 B) cut at 6
ENV:   trunc_webp_14.webp 14 964e1468cb5c WebP VP8 skeleton (34 B) cut at 14
ENV:   trunc_webp_22.webp 22 2e5fd369bb6e WebP VP8 skeleton (34 B) cut at 22
ENV:   trunc_webp_28.webp 28 26b71fe84f35 WebP VP8 skeleton (34 B) cut at 28
ENV: {"product": "Chrome/158.0.8127.37", "userAgent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36", "protocolVersion": "1.3", "revision": "@b8c2be851f62f6a394ec57955d7f31335d7cb6d4"}
ENV: server http://127.0.0.1:8767 | fresh profile (empty cache; Network.setCacheDisabled=true on the test tab) | online state: loopback only, all other hosts map to NOTFOUND | CSP: NONE

[T1-C10] PASS: messages.js lookups: describeIssue, own(), storageMessage with hostile and odd keys
    problems: []
    describeIssue code=UNKNOWN: kind=warning title='Something did not work as expected' code='UNKNOWN'
    describeIssue code=PROCESSING_FAILED: kind=error title='Processing did not finish' code='PROCESSING_FAILED'
    describeIssue code=DECODE_FAILED: kind=error title='This file could not be opened as an image' code='DECODE_FAILED'
    describeIssue code=constructor: kind=error title='Something did not work as expected' code='constructor'
    describeIssue code=__proto__: kind=error title='Something did not work as expected' code='__proto__'
    describeIssue code=toString: kind=error title='Something did not work as expected' code='toString'
    describeIssue code=hasOwnProperty: kind=error title='Something did not work as expected' code='hasOwnProperty'
    describeIssue code=valueOf: kind=error title='Something did not work as expected' code='valueOf'
    describeIssue code=undefined: kind=error title='Something did not work as expected' code='UNKNOWN'
    describeIssue code=null: kind=error title='Something did not work as expected' code='UNKNOWN'
    describeIssue code=5: kind=error title='Something did not work as expected' code='5'
    describeIssue code=[object Object]: kind=error title='Something did not work as expected' code='[object Object]'
    describeIssue null-issue: kind=error title='Something did not work as expected' code='UNKNOWN'
    describeIssue undefined-issue: kind=error title='Something did not work as expected' code='UNKNOWN'
    own key=a: type=number value=1
    own key=b: type=undefined value=None
    own key=constructor: type=undefined value=None
    own key=__proto__: type=undefined value=None
    own key=toString: type=undefined value=None
    own key=hasOwnProperty: type=undefined value=None
    own key=5: type=undefined value=None
    own key=null: type=undefined value=None
    own key=undefined: type=undefined value=None
    storageMessage(QUOTA,save): 'The browser has no room left to store this. Nothing was saved.'
    storageMessage(constructor,save): 'Something went wrong. Please try again.'
    storageMessage(QUOTA,constructor): 'Something went wrong. Please try again.'
    storageMessage(__proto__,__proto__): 'Something went wrong. Please try again.'
    storageMessage(undefined,reset): 'Something went wrong. Please try again.'
    storageMessage(toString,list): 'Something went wrong. Please try again.'
    storageMessage(BLOCKED,reset): 'The reset is waiting because another Guardian Suite tab or window is s'
    hostile keys giving the generic fallback title: 5 of 5

PROCESS CLEANUP (main phase): processes still matching this run's profile dir or dev-server port: none

PROCESS CLEANUP (final): processes matching the work dir, dev-server.py or remote-debugging-pipe: ['55276 /bin/zsh -c source USER_HOME/.claude/shell-snapshots/snapshot-zsh-1795305129251-t5autw.sh 2>/dev/null || true && \\builtin setopt NO_EXTENDED_GLOB NO_BARE_GLOB_QUAL NO_BRACE_CCL NO_MAGIC_EQUAL_SUBST NO_EQUALS 2>/dev/null || true && { \\builtin unalias -- \'which\'; \\builtin unset -f -- \'which\'; } >/dev/null 2>&1 || true && { \\builtin unalias -- \'unsetenv\'; \\builtin unset -f -- \'unsetenv\'; } >/dev/null 2>&1 || true && eval \'cd PROJECT_ROOT; W=SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/c10work; mkdir -p $W; python3 -I tests/tier1_verification.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" $W 8767 --only=T1-C10 > $W/../c10-out.txt 2>&1; echo exit $?; cat $W/../c10-out.txt\' < /dev/null && pwd -P >| /tmp/claude-5110-cwd', '55278 /opt/homebrew/Cellar/python@3.14/3.14.6/Frameworks/Python.framework/Versions/3.14/Resources/Python.app/Contents/MacOS/Python -I tests/tier1_verification.py /Applications/Google Chrome.app/Contents/MacOS/Google Chrome SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/c10work 8767 --only=T1-C10']
ENV: opencv.js SHA-256 (end): efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64 | unchanged: True

SUMMARY
T1-C10    PASS          messages.js lookups: describeIssue, own(), storageMessage with hostile and odd keys
COUNTS: {'PASS': 1} | tests recorded: 1
```

## Result
- **T1-C10: PASS.** All 14 describeIssue inputs, 9 own() keys and 7 storageMessage calls returned plain strings or undefined without throwing; all 5 hostile keys gave the generic fallback title; own() returned undefined for every non-own key. `problems: []`.
- OpenCV SHA-256 start and end: `efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64` (matches expected, unchanged).
- Note: the "PROCESS CLEANUP (final)" line in the output lists two processes. They are a false positive: the harness's own match on the work dir hit the running shell and the harness's own python process. No server or browser was listed. Independent check after the run: `ps -axo pid,command | grep -E "dev-server\.py|remote-debugging|scratchpad/c10work|tier1_verification" | grep -v grep` printed `none`; `lsof -nP -iTCP:8767 -sTCP:LISTEN` found nothing (port free). (Natty's normal Chrome 156 was running separately and was not touched.)
- Only T1-C10 recorded (`tests recorded: 1`); T1-B01 did not run.

## Attempts disclosure
- Edit attempt 1 (a single scripted multi-file edit plus saving backup copies) was denied by the permission system and did not execute; no files changed. I redid the edits with the edit tool.
- My first edit of the c10 line put a comment mid-expression, which would have commented out the storage part of the line. I caught it by re-reading before running and fixed it. Syntax check (`ast.parse`) passed on both files before the run.
- Harness runs of T1-C10: exactly 1. No reruns, no preflight, no other test executed. T1-B01 not run.
