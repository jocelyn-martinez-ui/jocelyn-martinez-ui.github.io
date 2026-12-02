# BRUME native production masters

The companion is a native v101 Kiwi scene inside a local .fig archive. OpenPencil 0.17.0 generated it from three placement definitions on the review branch, four image crops and the current three register SVG sources. It contains three individually composed masters, two variant sets and one visible page. Jocelyn’s original 29-board archive is a separate file at `../../../design/BRUME-Borrowed-Hours.fig`. The rendering engine resolves DM Sans Bold and Medium for 750 and 550 in the canonical ad exporter. The page explains this small weight difference.

## Reproduce the file

Use Node 24 with Zstandard support, OpenPencil CLI 0.17.0, kiwi-schema 0.5.0, fflate 0.8.2 and Python with Pillow, fontTools and Brotli available. The Node modules must resolve from this folder or via the Node module path. From this source folder, run these commands in sequence. They write a staging seed to the temporary directory. The seed keeps the original schema and empty document structure.

```sh
node native-file.cjs seed ../../../design/BRUME-Borrowed-Hours.fig /tmp/brume-anatomy-seed.fig
python3 prepare.py > /tmp/brume-anatomy-input.js
openpencil eval /tmp/brume-anatomy-seed.fig --stdin -o /tmp/brume-anatomy-raw.fig < /tmp/brume-anatomy-input.js
node native-file.cjs finish /tmp/brume-anatomy-raw.fig ../BRUME-Anatomy-Masters.fig
node native-file.cjs inspect ../BRUME-Anatomy-Masters.fig > ../native-readback.json
```

The final step promotes OpenPencil’s export-setting metadata into standard Kiwi export fields and links same-metric live text to native styles. The program also clears the white wrapper an SVG importer can introduce behind an otherwise transparent register. Source layer coordinates, CTA names and crop settings come directly from the existing display builder. The source SVG for each full-size register supplies its paths. Color and spacing variables are bound in the file. These placements are separately authored; resizing an ad to a different aspect ratio does not create a release unit.

## Inspect and render

`openpencil info ../BRUME-Anatomy-Masters.fig --json` reads the packed file. The preceding `inspect` command separately decodes the Kiwi message using its own embedded schema. To obtain the current master IDs, run the following from this folder. IDs change on regeneration.

```sh
openpencil eval ../BRUME-Anatomy-Masters.fig -c "return figma.currentPage.children.map(node => ({name:node.name,id:node.id}))"
openpencil export ../BRUME-Anatomy-Masters.fig --node 'ID_FROM_THE_LIST' -f png -s 1 -o proof.png
```

The three displayed PNGs came from this command against the saved file. Checked at native size for the visible product, type, CTA and transparent register field. The measured file inventory is linked from the review page. Technical references are the [OpenPencil scripting guide](https://openpencil.dev/developers/cli/scripting), [OpenPencil file-format guide](https://openpencil.dev/reference/file-format) and [Figma import guide](https://help.figma.com/hc/en-us/articles/360041003114-Import-files-to-the-file-browser).

## Evidence and authorship

The photos are crops of project-supplied AI-assisted imagery. The layout, component structure and source programs for this supplement were authored with AI assistance. Reopening the original yielded 10 display, 13 social and 6 email top-level artboards. The original live-text count of 274 includes expanded CTA labels. The supplement has three native ad masters, three native Auto Layout CTAs and three finish variants. The browser requested sign-in to import the original, and the authenticated Figma connection reached its Starter call limit after creating an empty cloud document. Local exports provide the review evidence. The hosted editor and Adobe applications have separate, pending verification. See the review page for manual exercises and the specific evidence to save.
