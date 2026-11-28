# Manual keyboard and screen-reader walkthrough

**Status: Planned. Not yet performed.** This is a checklist for the project owner to run by hand. Until it is done and Forge records the results, accessibility verification stays **incomplete**. The design **targets** WCAG 2.2 AA; nothing here claims it is met.

What exists today: an automated axe-core scan with 0 violations in 40 runs, which is not a substitute for this walkthrough ([targeted verification, section 4](../status/2026-11-26-targeted-verification.md)), and scripted keyboard checks in headless Chrome ([combined verification, section 2.7](../status/2026-11-25-combined-verification.md)). No screen-reader check has been done.

Where the expected results come from: [Wren's UX specification, files 05 and 08](../design/ux/05-interaction-and-accessibility.md). They are targets. If what you observe differs, write down what you observed. A difference is a finding, not a mistake in your testing.

## Before you start

- [ ] Use **synthetic data only**: the built-in practice example, and an image you made up yourself (for example a screenshot of a text you wrote). No real messages.
- [ ] Use a clean Chrome profile, or a private window, so Reset app data does not delete anything you need.
- [ ] Serve the app locally (see the [README](../../README.md#run-it-locally)) and open `http://127.0.0.1:8080/index.html`.
- [ ] Turn on VoiceOver: **Cmd+F5**. Basic keys: **VO** is Control+Option. VO+Right Arrow moves forward, VO+Space activates, VO+U opens the rotor (headings, links, form controls). Turn it off with Cmd+F5 again.
- [ ] Write down: your name, the date, macOS version, Chrome version, VoiceOver, and any display zoom setting. If you also test Safari, record it as a separate run.

Keyboard keys used below: **Tab** and **Shift+Tab** move between controls, **Enter** and **Space** activate, **Esc** closes dialogs.

How to record: tick the box if the expected result happened. If not, leave it unticked and write what happened in the notes line. Send the completed sheet to Orion so Forge can record it as evidence. Do not edit Forge's evidence files.

## A. Keyboard only (no mouse, VoiceOver off)

### A1. Every page (Home, ScamShield, My assessments, About, How it works, Resources)

- [ ] The first Tab stop is "Skip to main content", visible when focused, and Enter moves focus into the main content.
- [ ] Tab order follows the visual order: logo link, Home, My assessments, About, Appearance, then the page, then the footer.
- [ ] A visible focus ring appears on every control, in both light and dark appearance.
- [ ] No keyboard trap outside the dialogs.
- [ ] Appearance: choose "Match my device", "Light" and "Dark" with the keyboard. It applies at once and focus stays on the control.
Notes:

### A2. Home

- [ ] Tab reaches "Check something suspicious" (hero) and the ScamShield card link.
- [ ] The three other module cards say "Coming soon" and are not focusable.
- [ ] Footer links: How it works, Resources. (The specification lists About as well; the built footers have two. Record what you see.)
Notes:

### A3. ScamShield: upload to results

- [ ] Tab reaches "Choose an image" and "Try a practice example". Enter or Space on "Choose an image" opens the file picker.
- [ ] After choosing a file, focus moves to the "Check your image" heading. Nothing is processed yet.
- [ ] Tab reaches "Check this image", "Choose a different image", "Remove image".
- [ ] Enter on "Check this image" starts the check. Focus moves to the "Checking your image" heading. "Cancel" is reachable.
- [ ] When results appear, focus is on the result headline.
- [ ] The result headline wording is a state such as "Strong warning signs" or "Worth a closer look". It never says "safe" or "fraud".
- [ ] Text from the image appears as plain text. No web address found in the image is a link (Tab does not stop on it).
- [ ] "Why these signs matter" and "How we looked at your image" open with Enter or Space, and focus stays on the button.
- [ ] Try a wrong file type (for example a `.txt`). A message appears, nothing else changes, and you can try again by keyboard.
Notes:

### A4. Save, then My assessments

(Use your own image. The practice example cannot be saved.)

- [ ] "Save assessment" opens a dialog titled "Save this assessment?" and focus is on the title.
- [ ] Tab and Shift+Tab stay inside the dialog (Cancel, Save locally). **Record what you observe:** automated checks saw Tab also pass through the browser's own interface, which may be normal for a native dialog.
- [ ] Esc closes the dialog and focus returns to "Save assessment".
- [ ] Open it again and choose "Save locally". A confirmation appears, and "Undo save" and "Open My assessments" are offered.
- [ ] On My assessments, each row has an expand button and a separate Delete button. Delete opens an inline question with focus on "Keep it". "Keep it" returns focus to that row's Delete.
- [ ] Delete assessment removes one row, and focus moves to a sensible place.
- [ ] "Reset app data" opens a dialog with focus on "Cancel". Esc cancels and returns focus to "Reset app data". Confirming leads to an empty-state heading with focus on it.
Notes:

### A5. Zoom and small screens

- [ ] At 200% browser zoom, every page works with no sideways scrolling and no lost function.
- [ ] In a narrow window (about 320 px wide), upload, results, the Save dialog and the Reset dialog are all usable.
- [ ] Both appearances look readable for each screen above.
Notes:

## B. Screen reader (VoiceOver, with Chrome)

Record the browser and VoiceOver version. Listen for the order and the wording, not just whether it speaks.

### B1. Every page

- [ ] The page title is read and is different on each page.
- [ ] Landmarks exist (rotor: banner, navigation labelled "Main", main, footer).
- [ ] Headings make sense in order: one level 1, no skipped levels (rotor: Headings).
- [ ] The Appearance control is announced as "Appearance" with its current value.
- [ ] The logo link is announced as "Guardian Suite, home".
- [ ] Decorative icons and illustrations are not read out.
Notes:

### B2. ScamShield flow

- [ ] The file button is announced as "Choose an image".
- [ ] The preview image has a plain description and does not read out the file name as its description.
- [ ] While checking, a short message is announced at each step ("Step 1 of 5 ..."), not repeated, and not too chatty.
- [ ] "Checking was stopped." is announced after Cancel.
- [ ] When results appear, the headline is read (not read twice).
- [ ] Each canvas or picture in "How we looked at your image" has a text description that says what it shows. The QR outline is described in words.
- [ ] Untrusted text blocks have a visible label, and are read as text, not as links.
- [ ] Error messages (wrong file type, a failed check) are announced without moving focus away.
Notes:

### B3. Save, My assessments, Reset

- [ ] The Save dialog is announced as a dialog, with its title. The background is not reachable.
- [ ] After saving, the confirmation is announced once.
- [ ] After Undo save, "Removed. This saved assessment is no longer in My assessments." is announced.
- [ ] Row buttons are named with the date and state (for example "Checked ..., ..."). Delete buttons are named with the date and time.
- [ ] "Assessment deleted." is announced after deleting one.
- [ ] The Reset dialog is announced as an alert dialog. After Reset the result line is announced.
Notes:

### B4. Static pages

- [ ] About, How it works and Resources can be read top to bottom in a sensible order.
- [ ] Links on Resources have clear names and say they open in a new tab.
Notes:

## C. Not covered by this sheet

Other screen readers, other browsers and devices, switch and voice control, and testing with representative users. These are future work and need the owner's approval.
