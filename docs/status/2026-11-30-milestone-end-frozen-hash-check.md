Publication copy: private references and local paths removed; original preserved privately.

# Milestone-end frozen engine hash check, 2026-11-30
Status: PASS for all three locations (8 of 8 match in each). Recorded as emitted.

## What was tested
SHA-256 of the 8 frozen analysis engine files, compared with the expected values in the brief `<development-workspace>/docs/milestones/2026-11-28-publication-candidate-preparation.md` (table at lines 138-147, recorded by Orion on 2026-11-28).
Locations: (A) `<development-workspace>` working copy; (B) `<publication-workspace>` working copy; (C) commit `60eedd8` in the publication repo (committed and deployed content).

Authorization: Natty, quoted by Orion: "Authorize Forge to perform the existing end-of-milestone integrity check against the eight frozen engine files and their approved baseline hashes. Read-only commands necessary for this specific check are authorized. Report the expected and actual hash comparison for all eight files. If any discrepancy is identified, stop and report it. Do not modify or restore files."

## Commands (exact)
A:
```
cd <development-workspace> && shasum -a 256 public/js/analysis/assess.js public/js/analysis/index.js public/js/analysis/rules.js public/js/analysis/signs.js public/js/analysis/text.js public/js/analysis/url.js public/js/contracts/analysis.js tests/analysis/fixtures.json
```
B:
```
cd <publication-workspace> && shasum -a 256 <same 8 paths>
```
C (for each path p):
```
GIT_OPTIONAL_LOCKS=0 git -C <publication-workspace> show 60eedd8:$p | shasum -a 256
```

## Environment
macOS (Darwin 25.3.0), zsh, 2026-11-30. Local files only, no network. Read-only commands; no file was modified or restored.

## Output (verbatim)
A (guardian-suite):
```
2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js
3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js
836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js
b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js
9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js
92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js
5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js
76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json
```
B (guardian-suite-publication):
```
2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js
3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js
836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js
b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js
9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js
92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js
5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js
76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json
```
C (commit 60eedd8):
```
== public/js/analysis/assess.js
2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  -
== public/js/analysis/index.js
3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  -
== public/js/analysis/rules.js
836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  -
== public/js/analysis/signs.js
b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  -
== public/js/analysis/text.js
9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  -
== public/js/analysis/url.js
92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  -
== public/js/contracts/analysis.js
5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  -
== tests/analysis/fixtures.json
76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  -
```

## Comparison (expected from brief vs 3 actual)
Match means the full 64-hex value is identical to the expected value (compared by reading; no scripted diff was run, as no other commands were authorized).

| File | Expected (brief) | A guardian-suite | B publication | C 60eedd8 |
|---|---|---|---|---|
| public/js/analysis/assess.js | 2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5 | match | match | match |
| public/js/analysis/index.js | 3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35 | match | match | match |
| public/js/analysis/rules.js | 836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545 | match | match | match |
| public/js/analysis/signs.js | b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6 | match | match | match |
| public/js/analysis/text.js | 9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716 | match | match | match |
| public/js/analysis/url.js | 92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b | match | match | match |
| public/js/contracts/analysis.js | 5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690 | match | match | match |
| tests/analysis/fixtures.json | 76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372 | match | match | match |

## Observed / Interpretation / Unresolved
- Observed: 24 of 24 actual values equal the expected value. No discrepancy.
- Interpretation: the 8 frozen files are unchanged from the 2026-11-28 baseline in both working copies and in commit 60eedd8, as of this run.
- Unresolved: no start-of-milestone hash record was re-read here, only the brief's 2026-11-28 table. Intermediate states between 2026-11-28 and now were not checked.

## Limitations
- Matches were compared by eye, not by a scripted comparison.
- Covers only these 8 files and these 3 locations. Other files in the repos were not hashed.
- Forge cannot verify its own test method; the output is the evidence.
