# How to contribute

There are five ways to help, each with its own rules:

| Way | What you give | Agreement | What you keep | What you get |
|---|---|---|---|---|
| **Quality reports** | anonymous numbers from an analysis (no video) | none | everything | improvements for your camera type |
| **Corrections and GPS** (from the app) | "1-minute corrections" answers and the error measured with your GPS (numbers only) | none | everything | more reliable per-player figures |
| **Issues** (bugs, ideas) | a description | none | everything | — |
| **Data** (videos, frames, annotations) | material to improve the models | [DATA_CONTRIBUTION.md](DATA_CONTRIBUTION.md) | ownership; you can ask for deletion | credit in `CONTRIBUTORS.md` if you want |
| **Code and docs** | pull requests | [CLA.md](CLA.md) | authorship and copyright | credit in the history and `CONTRIBUTORS.md` |

### 1. Quality reports (most helpful)
*If you don't code, use the app's button (point 1b): it's the same.*

Analyse one of your matches and share the anonymous report: camera type, resolution, time, calibration quality,
players placed, how many "1-minute corrections" you made… **no video, no names, no places and no match date** (it does include the Pizarra version number): `.venv/bin/python tools/bench_report.py <match id>`.
Paste it into an issue (on GitHub: "Issues" tab → "New issue") using the "Benchmark result" template. Check first
that it doesn't identify anyone. The report also includes your PC model, system and Pizarra version.

### 1b. From the app, without writing anything
- **Match menu → "Send anonymous report":** the analysis numbers, ready to send. If the app has no destination
  configured, it saves it in **Downloads**: send it to **learntouseai@gmail.com** (subject "Pizarra feedback").
- **Library → "Experimental: test models with my marked points":** if you marked points in "Calibrate", the app
  compares the models against your points on your PC and offers to send only the result. That's how we choose which
  model goes into the next version with evidence from many clubs, without receiving any image.

### 1c. Does your club use GPS (vests, watches)?
This is the most valuable help: it tells us how wrong Pizarra is on distance and speed. Export a player's session as
**GPX or TCX**. In the app: click the player → **Compare with GPS** → choose the file and type the time the
recording started → **Send the result (anonymous)**. From the source code you can also run:

```bash
.venv/bin/python tools/gps_compare.py <match id> <player label or name> session.gpx --inicio 17:02:30 --out gps.json
```

It compares the same seconds and saves only the error (no positions, names or dates). Send `gps.json` as an
anonymous report.
- Results from all clubs: a public quality dashboard generated with `tools/reports_dashboard.py` (not published yet;
  it will be linked here).

### 2. Issues
- **Bug**: camera and pitch type, what happened and the message shown.
- **Idea**: the coach's problem before the solution.
- Don't attach videos or screenshots where players can be recognised.

### 3. Training data
Amateur videos are what Pizarra needs most. They're only accepted if you have the right to share them and the
**permission of the people who appear**. Terms in [DATA_CONTRIBUTION.md](DATA_CONTRIBUTION.md): we don't
publish your videos, you can ask for deletion, and they're only used to improve the analysis. From the app: match menu → **"Share to improve Pizarra…"** prepares an
package (no video, heads of detected people blurred; check it first) that you send to **learntouseai@gmail.com**; **don't upload them to issues**.

### 4. Code
1. Open or pick an issue and say what you'll do.
2. Fork and branch; small, focused changes.
3. Tests: `for t in tests/test_*.py; do .venv/bin/python $t; done`
4. If results change (calibration, detection, metrics), attach before/after quality reports.
5. Pull request with the template and the CLA sentence:
   > I have read the CLA and accept it for this and my future contributions to Pizarra.

**Why a CLA:** you remain the author of your code; the CLA lets us also distribute it under other licences (e.g. a
commercial version to fund the project) without asking every contributor.

**Rules:** Python 3.12; avoid new dependencies, never with AGPL-3.0-incompatible licences (add any new one to
`docs/COMPONENTES.md`); interface texts in Spanish with their translation in `web/assets/i18n-en*.js`; better a gap
than false data.

### Feedback
Write to **learntouseai@gmail.com** with the subject **"Pizarra feedback"**.

### Conduct and legal
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [LEGAL.md](LEGAL.md) · [PRIVACY.md](PRIVACY.md)
