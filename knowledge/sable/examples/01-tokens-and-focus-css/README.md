# Example 01: illustrative tokens and focus CSS

**Status: Untested.** Copied unchanged from section 7 of [the visual specification](../../../../docs/design/ui/warm-and-wise-visual-spec.md), where it is labelled "untested, illustrative only" and "not application code". It was not run, linted or rendered, either by Sable or when copied here. The built stylesheets are `public/css/tokens.css` and `public/css/base.css` (Sage's files); this snippet is not them and may differ from them.

## What it shows

- Light tokens on `:root` and dark tokens under `[data-theme="dark"]`, with the hex values from the spec's section 3.2.
- The suite-wide focus style: a 3px ring with a 2px offset, on `:focus-visible`.
- A dashed outline for the "unable" result state, so the state is not carried by colour alone.
- An image preview capped at 16rem high.
- A reduced-motion rule that removes animation and transition.

## The snippet

```css
/* untested, illustrative only */
:root{
  --gs-bg-page:#FAF8F5; --gs-bg-surface:#FFFFFF; --gs-text:#1E201E; --gs-text-2:#4B544F;
  --gs-brand:#1B4D3E; --gs-focus:#1B4D3E; --gs-border-strong:#6B7770;
}
[data-theme="dark"]{
  --gs-bg-page:#121417; --gs-bg-surface:#1A1E22; --gs-text:#EDF1EE; --gs-text-2:#B7C2BB;
  --gs-brand:#A8D9C2; --gs-focus:#A8D9C2; --gs-border-strong:#7E8C84;
}
:focus-visible{outline:3px solid var(--gs-focus);outline-offset:2px}
.result[data-state="unable"]{border:2px dashed var(--gs-text-2)}
.preview img{max-width:100%;height:auto;max-height:16rem;object-fit:contain}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
```

## How a reviewer could check it (not done)

Load it in a plain HTML page, switch `data-theme`, and compare computed colours with the table in spec section 3.2. Any such run belongs in a Forge evidence file; none exists for this snippet.
