# PROOF — The Art of Creative Production

A production handoff for Issue 01, Between Intention and Execution. Jocelyn Martinez’s self-directed portfolio project includes fictional stakeholder feedback, generated image sources and original typesetting, image composites, campaign artwork and motion.

Channel paths in the table start inside the ZIP’s edition/ folder. The sibling marketing/ folder holds the four retained campaign masters.

## Find the working file

| Channel | First file to open after extraction | Editable material and delivery format |
| --- | --- | --- |
| Journal | journal/issue-01-screen.pdf | The screen proof is trimmed for reading. The print PDF has page boxes, process color, selectable text and a working CMYK intent. The source ZIP contains linked assets, fonts, layout data, a rebuild script and an InDesign reconstruction. |
| Identity and collateral | print/proof-print-room.zip | SVG artwork, full-size process PDF flats, separate finishing plates, a vector standards PDF and Illustrator reconstruction. Read the finishing matrix before using the tooling. |
| Image production | image/proof-image-masters.zip | Three layered PSDs, six masks, base plates, adjustment recipes and rebuild assets. The original photographic plates are AI-generated. |
| Advertising and email | campaign/placement-matrix.csv and campaign/emails.json | Exact placement sizes, editable SVGs, JPEG exports, eight HTML messages, plain text and tracking conventions. Existing source masters are retained under marketing/. Reader and event links point to the portfolio demonstration. |
| Motion | motion/renders/release-film.mp4 | Six web films, a separate 1080p feature master, captions and original synthesised sound. The motion kit includes eight independent picture clips, a stereo WAV, edit XML and three After Effects reconstruction studies. Extract motion/motion-handoff.zip for the source materials. |
| Client communications | capabilities/files/capabilities.pptx | Editable PowerPoint and Word documents, SVG artboards, PDF presentation and reading proofs. Fees and timelines are illustrative. |
| Stakeholder revisions | review/briefs.json and review/measurements.txt | Each brief names a stakeholder request, audience, constraint, initial concept, feedback, change, file pair and QA check. The PDF/JPEG siblings in review/art/ are the submitted and revised artwork. |
| Release management | handoff/production-tracker.csv | Delivery stage, evidence, outstanding verification and source ownership by channel. The inventory identifies file sizes and SHA-256 checksums for the edition’s working files and finished outputs. |

## Continue the project

Keep the channel folders and relative paths when extracting or rebuilding a kit. Consult its local README and dependency list before running a script. Install the included licensed typefaces where a reconstruction requires them. The full site code is in the portfolio repository under proof/. The download contains production assets; open the published case study for the browser galleries.

For the revision rebuild, place review/, image/ and journal/ together. Extract the journal source kit into journal/source/ so build.py can resolve the four fonts under journal/source/fonts/. The shared input image is image/assets/acetate-source.jpg.

## Revision history and naming

The baseline screen journal used 12 flattened pages. The current release adds a 24-page live-type issue and preserves the earlier PDF at its original portfolio address. The initial campaign, proofing controls and earlier studio commissions remain in the site archive. The case audit records the original file properties and the rationale for each intervention.

Review specimens use PROOF_channel_item_format_rNN.ext. The conspicuously named reader-card-final.pdf is the supplied faulty R01 specimen in the fictional print brief. A new version needs a fresh review against its own file. Record changes to copy, art, accessibility and output separately. Rebuild the manifest after a replacement so the downloaded package and inventory agree.

## Release boundaries

The scripts and layered deliverables are identified by their actual format. InDesign, Illustrator and After Effects reconstructions and Premiere-compatible edit interchange need testing in the corresponding Adobe applications. The reports identify the PDF properties that were measured. Vendor profiles, final PDF/X conformance, stock, folding, binding and finishes require printer review. Email QA covers the published portfolio examples; production sending and native inbox rendering remain unverified.
