# Design assets intake check, 2026-11-24
Status: COMPLETE for the checks listed; no credential hits; 0 images classed "concern"; 14 of 15 files at expected path, 1 naming discrepancy (not renamed). Not "verified" for anything else.

Test evidence about files, not about the app. Forge cannot verify its own scripts; the scripts below were written by Forge and are unreviewed.

## What was tested
The 15 design reference images under docs/design/ (presence, placement, file type, dimensions, SHA-256, filesystem and embedded metadata, visible content, credential regexes). Commit: HEAD 555c66f on feat/mvp-core; docs/design/ is untracked, nothing was staged or committed. Authorization: Natty, quoted 2026-11-24, relayed by Orion. Frozen files: none listed for this task; no frozen-file hashing performed.

## Commands (exact)
- `find docs/design -type f | sort`
- `git check-ignore -v $(find docs/design -name .DS_Store)`
- Per file: `file -b`, `sips -g pixelWidth -g pixelHeight -g hasAlpha -g dpiWidth`, `mdls -name kMDItemWhereFroms -name kMDItemCreator -name kMDItemAuthors -name kMDItemLatitude -name kMDItemLongitude -name kMDItemAcquisitionMake -name kMDItemAcquisitionModel -name kMDItemComment -name kMDItemCopyright -name kMDItemProfileName -name kMDItemEncodingApplications -name kMDItemContentCreationDate -name kMDItemFSOwnerUserID`, `xattr <file>` (names only), SHA-256 and size via python3 hashlib.
- `python3 -I meta.py` (stdlib only): PNG chunk walker (chunk-type counts; tEXt/zTXt/iTXt decoded; eXIf check), JPEG segment walker (APP segments, Exif keyword scan, XMP, APP11 printable strings), credential regex (AKIA..., ghp_, sk-, xox, BEGIN, api key, secret, token, password, Bearer) over decoded text metadata and over printable runs of raw bytes, and a search for the macOS username in raw bytes. The macOS username is masked as <username>.
- `python3 -I cabx.py <png>`: printable strings of the PNG caBX (C2PA) chunk, filtered, for two sample PNGs (homepage-light, homepage-alternative-banner). The other 4 AI-origin PNGs share the same chunk layout but their caBX content was NOT dumped.
- Visible content: each image opened with the Read tool and inspected by the agent.

## Environment
macOS (Darwin 25.3.0), built-in tools only (file, sips, mdls, xattr, python3 -I), offline-capable, no network used, no installs.

## Output (verbatim)
### Presence and git-ignore
```
docs/design/.DS_Store
docs/design/branding/guardian-suite-logo-original.jpeg
docs/design/references/.DS_Store
docs/design/references/alternatives/homepage-alternative-banner.png
docs/design/references/alternatives/homepage-alternative-centered-dark.png
docs/design/references/alternatives/homepage-alternative-centered.png
docs/design/references/functional/my-assessments.png
docs/design/references/functional/save-assessment-consent.png
docs/design/references/functional/scamshield-analysis-detail.png
docs/design/references/functional/scamshield-assessment-structure.png
docs/design/references/functional/scamshield-upload-initial-state.png
docs/design/references/functional/suite-module-hierarchy.png
docs/design/references/primary/homepage-dark.png
docs/design/references/primary/homepage-light.png
docs/design/references/primary/scamshield-assessment.png
docs/design/references/primary/scamshield-processing.png
docs/design/references/primary/scamshield-upload.png
.gitignore:2:.DS_Store	docs/design/.DS_Store
.gitignore:2:.DS_Store	docs/design/references/.DS_Store
```
### Per-file metadata (meta.py output, full)
```
===== docs/design/branding/guardian-suite-logo-original.jpeg
size 1382845 sha256 069b5d7c1a84e5703be857169264e69f47eda61f1df3e812b274c321e8be789f
file: JPEG image data, JFIF standard 1.01, aspect ratio, density 1x1, segment length 16, baseline, precision 8, 2752x1536, components 3
pixelWidth: 2752
  pixelHeight: 1536
  hasAlpha: no
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-22 20:45:27 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = "sRGB IEC61966-2.1" | kMDItemWhereFroms           = (null)
xattr names: com.apple.macl, com.apple.quarantine
  APP11 printable strings: ['jumdc2pa', 'Gjumdc2ma', 'urn:c2pa:e4068cf6-0c00-8b0c-a06b-4a408f427ae8', '(jumdc2cs', 'c2pa.signature', 'Google LLC1-0+', '$Google C2PA Media Services 1P ICA G30', '261027161446Z', '271022161445Z0k1', 'Google LLC1', "Google System 600321)0'", ' Google Media Processing Services0Y0', '>:9j90', 'http://c2pa-ocsp.pki.goog/04', '(http://pki.goog/c2pa/media-1p-ica-g3.crt0', '$01a10ed8-79c1-721d-9d7c-3a92565803010', 'Google LLC1', 'Google C2PA Root CA G30', '250508223626Z', '300508223626Z0Q1', 'Google LLC1-0+', '$Google C2PA Media Services 1P ICA G30v0', ' http://pki.goog/c2pa/root-g3.crt0&', 'http://c2pa-ocsp.pki.goog/0', 'ho>O<v', 'dpad2F', 'erVals', 'hocspVals', 'Google LLC1', 'C2PA OCSP Responder', '20261122173700Z0', '20261122173732Z', '20261129173732Z0', 'Google LLC1-0+', '$Google C2PA Media Services 1P ICA G30', '261119023620Z', '261219023619Z0@1', 'Google LLC1', 'C2PA OCSP Responder0Y0', 'r|xKA+', '(http://pki.goog/c2pa/media-1p-ica-g3.crt0', 'gsigTst2', 'itstTokens', '20261122203244Z0', 'Google LLC1.0,', '%Google C2PA Core Time-Stamping ICA G30', '250908134857Z', '310909014856Z0T1', 'Google LLC100.', "'Google Core Time Stamping Authority T100Y0", 'http://c2pa-ocsp.pki.goog/04', '(http://pki.goog/c2pa/core-tsa-ica-g3.crt0', 'Google LLC1', 'Google C2PA Root CA G30', '250508223626Z', '400508223626Z0R1', 'Google LLC1.0,', '%Google C2PA Core Time-Stamping ICA G30v0', ' http://pki.goog/c2pa/root-g3.crt0&', 'http://c2pa-ocsp.pki.goog/0']
JPEG segments: [('APP0', 16, 'JFIF'), ('APP11', 20246, 'JP'), ('0xDB', 132, ''), ('0xC0', 17, ''), ('0xC4', 31, ''), ('0xC4', 101, ''), ('0xC4', 29, ''), ('0xC4', 81, ''), 'SOS']
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): ['Token', 'Token']
username string in raw bytes: False
===== docs/design/references/alternatives/homepage-alternative-banner.png
size 1408696 sha256 21e379f68fdb52da4522de4afcf534d9eed105e14a2ee2ed75d6e46d13d865e9
file: PNG image data, 1536 x 1024, 8-bit/color RGB, non-interlaced
pixelWidth: 1536
  pixelHeight: 1024
  hasAlpha: no
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:42:53 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://chatgpt.com/", |     "https://chatgpt.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'caBX': 1, 'IDAT': 1, 'IEND': 1} | eXIf present: False
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): ['Token']
username string in raw bytes: False
===== docs/design/references/alternatives/homepage-alternative-centered-dark.png
size 589170 sha256 2d9c3580a28429e9313b1b135b19024d51e4b918fea8a97a1d236d37f11c2758
file: PNG image data, 3024 x 1964, 8-bit/color RGBA, non-interlaced
pixelWidth: 3024
  pixelHeight: 1964
  hasAlpha: yes
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:47:18 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://www.canva.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'iTXt': 1, 'IDAT': 145, 'IEND': 1} | eXIf present: False
  TEXT iTXt XML:com.adobe.xmp = <?xpacket begin='﻿' id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about='' xmlns:xmp='http://ns.adobe.com/xap/1.0/'><xmp:CreatorTool>Canva (Lightspeed Local)</xmp:CreatorTool></rdf:Description>
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): none
username string in raw bytes: False
===== docs/design/references/alternatives/homepage-alternative-centered.png
size 721136 sha256 0b5f857a5ef74c36e673e3f04d84dde5b0499467d7ab5931c51d594dacf59d66
file: PNG image data, 3024 x 1964, 8-bit/color RGBA, non-interlaced
pixelWidth: 3024
  pixelHeight: 1964
  hasAlpha: yes
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:46:29 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://www.canva.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'iTXt': 1, 'IDAT': 177, 'IEND': 1} | eXIf present: False
  TEXT iTXt XML:com.adobe.xmp = <?xpacket begin='﻿' id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about='' xmlns:xmp='http://ns.adobe.com/xap/1.0/'><xmp:CreatorTool>Canva (Lightspeed Local)</xmp:CreatorTool></rdf:Description>
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): none
username string in raw bytes: False
===== docs/design/references/functional/my-assessments.png
size 521328 sha256 9b5e966faa535a9f7c3c306f5e73f38a0cdb9245d13f97a9e8b3a6e5ef6bc5a6
file: PNG image data, 3024 x 1964, 8-bit/color RGBA, non-interlaced
pixelWidth: 3024
  pixelHeight: 1964
  hasAlpha: yes
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:48:39 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://www.canva.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'iTXt': 1, 'IDAT': 128, 'IEND': 1} | eXIf present: False
  TEXT iTXt XML:com.adobe.xmp = <?xpacket begin='﻿' id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about='' xmlns:xmp='http://ns.adobe.com/xap/1.0/'><xmp:CreatorTool>Canva (Lightspeed Local)</xmp:CreatorTool></rdf:Description>
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): none
username string in raw bytes: False
===== docs/design/references/functional/save-assessment-consent.png
size 485885 sha256 81f92c0dec7c270a78263ae9ad911fe83ecde4908c90b5439abd85b4e6381207
file: PNG image data, 3024 x 1964, 8-bit/color RGBA, non-interlaced
pixelWidth: 3024
  pixelHeight: 1964
  hasAlpha: yes
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:48:09 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://www.canva.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'iTXt': 1, 'IDAT': 120, 'IEND': 1} | eXIf present: False
  TEXT iTXt XML:com.adobe.xmp = <?xpacket begin='﻿' id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about='' xmlns:xmp='http://ns.adobe.com/xap/1.0/'><xmp:CreatorTool>Canva (Lightspeed Local)</xmp:CreatorTool></rdf:Description>
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): none
username string in raw bytes: False
===== docs/design/references/functional/scamshield-analysis-detail.png
size 561908 sha256 a4d4783ce9c1caba050acd9f5d72bfdaa099a064501b446defabe986127bb113
file: PNG image data, 3024 x 1964, 8-bit/color RGBA, non-interlaced
pixelWidth: 3024
  pixelHeight: 1964
  hasAlpha: yes
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:46:55 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://www.canva.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'iTXt': 1, 'IDAT': 138, 'IEND': 1} | eXIf present: False
  TEXT iTXt XML:com.adobe.xmp = <?xpacket begin='﻿' id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about='' xmlns:xmp='http://ns.adobe.com/xap/1.0/'><xmp:CreatorTool>Canva (Lightspeed Local)</xmp:CreatorTool></rdf:Description>
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): none
username string in raw bytes: False
===== docs/design/references/functional/scamshield-assessment-structure.png
size 693000 sha256 af33fb95839030349aabae5680dd62f19d7028ca9cff1bb9ebaadb17e258be67
file: PNG image data, 3024 x 1964, 8-bit/color RGBA, non-interlaced
pixelWidth: 3024
  pixelHeight: 1964
  hasAlpha: yes
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:47:42 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://www.canva.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'iTXt': 1, 'IDAT': 170, 'IEND': 1} | eXIf present: False
  TEXT iTXt XML:com.adobe.xmp = <?xpacket begin='﻿' id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about='' xmlns:xmp='http://ns.adobe.com/xap/1.0/'><xmp:CreatorTool>Canva (Lightspeed Local)</xmp:CreatorTool></rdf:Description>
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): none
username string in raw bytes: False
===== docs/design/references/functional/scamshield-upload-initial-state.png
size 544364 sha256 6ccc11b523a708f46a7f773ee59b54d7bf51860cf72e279b509733f80d03b34c
file: PNG image data, 3024 x 1964, 8-bit/color RGBA, non-interlaced
pixelWidth: 3024
  pixelHeight: 1964
  hasAlpha: yes
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:49:08 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://www.canva.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'iTXt': 1, 'IDAT': 134, 'IEND': 1} | eXIf present: False
  TEXT iTXt XML:com.adobe.xmp = <?xpacket begin='﻿' id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about='' xmlns:xmp='http://ns.adobe.com/xap/1.0/'><xmp:CreatorTool>Canva (Lightspeed Local)</xmp:CreatorTool></rdf:Description>
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): none
username string in raw bytes: False
===== docs/design/references/functional/suite-module-hierarchy.png
size 587577 sha256 5a6b9cf78563a4978651a8da845e7198f1100ed1afeab84f2eaacf19c88db321
file: PNG image data, 3024 x 1964, 8-bit/color RGBA, non-interlaced
pixelWidth: 3024
  pixelHeight: 1964
  hasAlpha: yes
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:45:38 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://www.canva.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'iTXt': 1, 'IDAT': 144, 'IEND': 1} | eXIf present: False
  TEXT iTXt XML:com.adobe.xmp = <?xpacket begin='﻿' id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about='' xmlns:xmp='http://ns.adobe.com/xap/1.0/'><xmp:CreatorTool>Canva (Lightspeed Local)</xmp:CreatorTool></rdf:Description>
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): none
username string in raw bytes: False
===== docs/design/references/primary/homepage-dark.png
size 1602606 sha256 f15c7440afb9c77987d3eea8105f60ffa474e680797be457caedb0d38f75d97a
file: PNG image data, 1199 x 1312, 8-bit/color RGB, non-interlaced
pixelWidth: 1199
  pixelHeight: 1312
  hasAlpha: no
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:42:52 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://chatgpt.com/", |     "https://chatgpt.com/" | )
xattr names: com.apple.lastuseddate#PS, com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'caBX': 1, 'IDAT': 1, 'IEND': 1} | eXIf present: False
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): ['Token']
username string in raw bytes: False
===== docs/design/references/primary/homepage-light.png
size 1622234 sha256 d7b664a48a02ddd975d7fe81dfbc0323c11e8b10593c186d759c94a73a1dfa7b
file: PNG image data, 1536 x 1024, 8-bit/color RGB, non-interlaced
pixelWidth: 1536
  pixelHeight: 1024
  hasAlpha: no
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:42:52 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://chatgpt.com/", |     "https://chatgpt.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'caBX': 1, 'IDAT': 1, 'IEND': 1} | eXIf present: False
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): ['Token']
username string in raw bytes: False
===== docs/design/references/primary/scamshield-assessment.png
size 1600603 sha256 c442d8836727645f80f448f2e68c1a3bcb6655536e0ddb4637022e53bff7bb1d
file: PNG image data, 1199 x 1312, 8-bit/color RGB, non-interlaced
pixelWidth: 1199
  pixelHeight: 1312
  hasAlpha: no
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:42:54 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://chatgpt.com/", |     "https://chatgpt.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'caBX': 1, 'IDAT': 1, 'IEND': 1} | eXIf present: False
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): ['Token']
username string in raw bytes: False
===== docs/design/references/primary/scamshield-processing.png
size 1516603 sha256 cab0275d8d616201b837859d9b653e1c1453053986b79c3f83c3f97747363ec2
file: PNG image data, 1536 x 1024, 8-bit/color RGB, non-interlaced
pixelWidth: 1536
  pixelHeight: 1024
  hasAlpha: no
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:42:55 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://chatgpt.com/", |     "https://chatgpt.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'caBX': 1, 'IDAT': 1, 'IEND': 1} | eXIf present: False
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): ['Token']
username string in raw bytes: False
===== docs/design/references/primary/scamshield-upload.png
size 1518162 sha256 1a9d5428af2d6c21497acc408b8830a336003eeba7b3a8f564cfa5026e822101
file: PNG image data, 1536 x 1024, 8-bit/color RGB, non-interlaced
pixelWidth: 1536
  pixelHeight: 1024
  hasAlpha: no
  dpiWidth: 72.000
mdls: kMDItemAcquisitionMake      = (null) | kMDItemAcquisitionModel     = (null) | kMDItemAuthors              = (null) | kMDItemComment              = (null) | kMDItemContentCreationDate  = 2026-11-24 18:42:54 +0000 | kMDItemCopyright            = (null) | kMDItemCreator              = (null) | kMDItemCreator              = (null) | kMDItemEncodingApplications = (null) | kMDItemFSOwnerUserID        = 501 | kMDItemLatitude             = (null) | kMDItemLongitude            = (null) | kMDItemProfileName          = (null) | kMDItemWhereFroms           = ( |     "https://chatgpt.com/", |     "https://chatgpt.com/" | )
xattr names: com.apple.macl, com.apple.metadata:kMDItemWhereFroms, com.apple.quarantine
PNG chunks: {'IHDR': 1, 'caBX': 1, 'IDAT': 1, 'IEND': 1} | eXIf present: False
credential regex hits in text metadata: none
credential regex hits in raw bytes (ascii printable runs): ['Token']
username string in raw bytes: False
```
### caBX (C2PA) strings, sample of 2 PNGs
```
homepage-light.png: claim_generator_info "OpenAI Media Service API"; action created, softwareAgent name "ChatGPT" version "gpt-image", digitalSourceType trainedAlgorithmicMedia; signer "OpenAI OpCo, LLC" / "OpenAI Media Service"; cert via SSL.com C2PA CA; timestamp 2026-11-24T18:42:05Z
homepage-alternative-banner.png: same claim generator and action; signer "OpenAI OpCo, LLC" / "OpenAI Media Service", CA "Trufo C2PA Claim Signing CA (2025)"; timestamp 2026-11-24T18:41:49Z
"Token" regex hit in all 6 caBX files and the JPEG = the C2PA field name "itstTokens" (timestamp tokens), not a credential.
```
(Lightly condensed from the printed list for readability; the raw list was printed in the session. Strings otherwise as emitted.)

## Observed
Placement and naming
- 15 of 15 image files exist. 14 match the expected paths. 1 naming discrepancy: expected `alternatives/homepage-alternative-centered-light.png`, actual `alternatives/homepage-alternative-centered.png`. Not renamed.
- Two .DS_Store files exist and both are covered by .gitignore line 2 (`.DS_Store`). Not deleted.

Dimensions (sips): logo 2752x1536 JPEG; primary light/upload/processing 1536x1024 RGB; primary dark and assessment 1199x1312 RGB; banner 1536x1024; all 8 Canva-origin PNGs (alternatives centered x2, functional x6) 3024x1964 RGBA. SHA-256 per file is in the meta output above.

| Group | Files | Embedded origin |
|---|---|---|
| primary (5) | homepage-light, homepage-dark, scamshield-upload, scamshield-assessment, scamshield-processing | PNG caBX chunk: C2PA manifest, OpenAI Media Service, ChatGPT gpt-image, trainedAlgorithmicMedia (dumped for homepage-light only; others show caBX chunk of similar size, content not dumped). mdls WhereFroms https://chatgpt.com/ |
| alternatives banner (1) | homepage-alternative-banner | same C2PA (OpenAI); WhereFroms chatgpt.com |
| alternatives centered x2, functional x6 (8) | all 8 | iTXt XMP CreatorTool "Canva (Lightspeed Local)"; WhereFroms https://www.canva.com/ |
| branding (1) | logo JPEG | APP11 JUMBF C2PA manifest, signer Google LLC ("Google C2PA Media Services"); the action/tool assertion was not decoded. No Exif/XMP; JFIF only |

Metadata findings
- No GPS/location, no Make/Model, no Authors, no Creator, no Copyright, no Comment, no eXIf chunk, no Exif segment in any file.
- Origin data present: kMDItemWhereFroms (chatgpt.com on 6 files, canva.com on 8 files; none on logo), xattrs com.apple.quarantine and com.apple.macl on all files, com.apple.lastuseddate#PS on homepage-dark. These are filesystem metadata, not inside the file bytes; git does not commit xattrs. Embedded in-file origin: C2PA manifests (OpenAI x6, Google x1) and Canva XMP CreatorTool (x8).
- Embedded text metadata contains no username, no email, no path, no account identifiers; username string not found in raw bytes of any file. Credential regex: no hits other than the "Token" field name noted above.
- C2PA manifests contain per-asset UUIDs and timestamps (2026-11-22 to 2026-11-24).

Visible content (agent review). Classification: clean / note / concern. No concern. No faces, real names, emails, phones, account numbers, real organisation domains, filesystem paths, usernames, browser tabs/bookmarks/profile UI seen. The only sample message is synthetic ("URGENT ACCOUNT ALERT ... Send us your verification code to restore access.").
1. logo (branding): clean. Shield "G" logo, "GUARDIAN SUITE" wordmark, dark navy.
2. homepage-light: note. Light home with hero and 4 module cards. AI-render text glitch ("be unintentionally exposing" rendered "ɔe"); no fabricated metrics. Nav includes About; primary-dark nav has Privacy instead (inconsistent).
3. homepage-dark: clean. Dark home, ScamShield "Available" badge, others "Coming soon".
4. scamshield-upload: note. Upload page; contains the claim "Your image is processed in this browser and isn't saved automatically." Unverified privacy claim (CLAUDE.md: not claimable until Forge verifies). "Try a sample image" button.
5. scamshield-assessment: note. "Strong warning signs identified ... not confirmation of fraud." Text glitch in "with certainty" (rendered "fiƞn"). Wording of severity banner is a design choice. No metrics.
6. scamshield-processing: note. Fabricated/unverified: "75%" progress bar; "This usually takes just a few seconds"; "This analysis happens on your device. Your image and text are not sent to any server." (unverified privacy claim). Nav typo "My assesments"; glyph artifact in "a few". Imitation progress, relevant to the preview rule (previews must be real output).
7. suite-module-hierarchy: clean. Module grid with ScamShield active; tagline "Your personal digital safety companion"; captured-frame style with white margins and black edge pixels.
8. scamshield-analysis-detail: note. Original vs processed image side by side, extracted text, steps checklist. Processed image preview is mock; must be real worker output in the app.
9. scamshield-assessment-structure: note. Contains placeholder copy "The engine's original explanation appears here." / "The engine's original recommendation appears here." Do not ship placeholders.
10. save-assessment-consent: note. "Guardian Suite is designed to process your scans on your device" (hedged, consistent with the design-goal rule); "Other people using the same browser profile may be able to access it." Wording needs Natty approval per storage rules.
11. my-assessments: note. Sample data: "3 saved assessments", dates November 22-24, 2026, labels "Strong warning signs", "Worth a closer look", "Unable to assess". Fictional sample entries; copy "Stored in this browser. You control what stays."
12. scamshield-upload-initial-state: clean. Initial upload state, "Nothing is saved automatically." (claim about behavior, to be tested before use).
13. homepage-alternative-banner: clean. Banner hero variant, "Available"/"Coming soon" badges; "a safer, more private digital life" is marketing wording.
14. homepage-alternative-centered: clean. Centered hero variant, shield-check illustration, tool chrome "Guardian Suite - homepage concept / Light / Dark".
15. homepage-alternative-centered-dark: clean. Dark counterpart.

Fabricated or unverified claims shown (implementers must not copy as-is): "75%" progress and "just a few seconds" (processing); "not sent to any server" (processing); "processed in this browser and isn't saved automatically" (upload); "Nothing is saved automatically" (upload-initial-state); "Strong warning signs identified" severity tier names; sample counts/dates in my-assessments; placeholder "engine's original explanation/recommendation" (structure). No accuracy figures, no "100% private", no user counts seen.

## Interpretation
No personal, location, or credential data was found in the image bytes or text metadata. The origin metadata shows the images were produced with AI tools (OpenAI ChatGPT image generation, Canva, and a Google C2PA-signed image for the logo). That is provenance, not sensitive data, but it should be considered before publishing (ownership/licence of AI-generated assets is not assessed here). The filesystem xattrs (chatgpt.com, canva.com, quarantine) are not part of a git commit. The in-file C2PA and XMP data would travel with the files if they are ever served from the site (a decision for Natty/Atlas; designs are in docs/, not a publish folder).

## Unresolved
- Naming discrepancy `homepage-alternative-centered.png` vs expected `-centered-light.png`: needs an owner decision (Sable/Wren/Orion); not renamed.
- caBX content dumped for 2 of 6 OpenAI PNGs only; Google manifest action assertion not decoded; logo creator tool unknown.
- Whether to strip C2PA/XMP before any publication: not decided.
- Whether committing AI-generated assets needs a licence note: not assessed.

## Limitations
- Visible review is the agent's visual judgment, not OCR-proof or exhaustive at full 3024x1964 resolution (images were viewed downscaled).
- Metadata parsers are Forge-written stdlib scripts, unreviewed; Forge cannot verify them. No second tool cross-checked them (no exiftool allowed).
- Credential regex is a heuristic and covers only the listed patterns.
- Not tested: the application, any network behavior, accessibility or contrast of the designs, color/design correctness against specifications.
- The brief extraction (step 1 of the task) is recorded separately and its text is not included here: 39295 chars, SHA-256 of the saved file with trailing newline aa300abb546c39e9926279b9d63a2f449bd392a75724e9cbd0ba780050802de9 (text without newline begins c598b12801ab6c37).
