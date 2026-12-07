# website

The study site: both groupings of the same 75 learners, the evidence list, the interval chart for both bootstrap seeds, a finite playback and a JSON export of the comparison.

- `npm ci`, then `npm run build` (runs build/project_data.py, which copies study fields from results/ into public/data.json and asserts the validation and rerun passed, then vite build into dist/).
- `npm run check`: build/check_projection.py compares every field in the data back to results/.
- `npm run preview`: serves dist/ on 127.0.0.1.
- SITE_BASE sets the base path at build time (default `./`).
- tools/check_export.py checks an exported comparison card.

Design notes: UI-SPEC.md, palette.json, UNSLOP_REVIEW.md.
