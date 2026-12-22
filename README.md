<p align="center"><img src="assets/pizarra.svg" width="560" alt="Pizarra · Football match analysis"></p>

> **Pizarra is under continuous development.** Estimates may change between versions. [Coach’s quick guide](QUICKSTART.md)

# Pizarra for Windows

> [!IMPORTANT]
> **Read before installing Pizarra on your PC**
>
> **What it is.** Pizarra is part of a research project that uses open-source AI models to give coaches and players better information about amateur football matches. Its figures are estimates. See [Limitations](#limitations).
>
> **This Windows preview is unsigned.** Windows may warn you about an unknown publisher. Review the [source](../../) or [build your own copy](COMPILAR.md) before deciding whether to run it.
>
> Pizarra is provided “as is”, without warranty. See [LEGAL.md](LEGAL.md).

**Windows preview 0.12.0-win.2** · [Download for Windows x64](https://github.com/aulafy/pizarra-app-windows/releases/latest/download/Pizarra-Windows-x64.zip) · [All versions](https://github.com/aulafy/pizarra-app-windows/releases) · [What's new](CHANGELOG.md) · [Versioning](RELEASING.md) · [Pizarra for Mac](https://github.com/aulafy/pizarra-app-mac)

**Pizarra** analyses football match videos on your PC: it places players on the pitch, tracks the ball, measures
possession, team shape and physical output, and prepares a PDF report for the coach.
**Everything stays on your computer**: videos are never uploaded and the app sends nothing unless you click a button
to do so.

It's **free, open-source software, in development**. Before using it, read [what it does well and what it
doesn't](#limitations).

### Requirements

Windows 10 or 11 x64, Microsoft Edge or Chrome, and several GB of free space plus room for your videos. Internet is required for initial setup and [model downloads](MODELOS.md). Analysis runs locally. Setup checks for NVIDIA drivers and otherwise installs the CPU build.

### Installation (3 steps, no technical knowledge needed)

1. Download **Pizarra-Windows-x64.zip** from the [latest version](https://github.com/aulafy/pizarra-app-windows/releases/latest). Choose **Extract All** and pick a writable folder.
2. Open **Pizarra.exe**. The first launch installs Python and the analysis tools. Leave the console open while you work.
3. Click **Download models** in Matches. Once setup finishes you can analyse videos offline.

Keep the folder, including `web/data`, which holds your local library. Back it up before updating. Close the console window to stop Pizarra.

### Getting started

1. Click **Upload match** and choose a video. Read the recording tips first.
2. Wait for the analysis. Processing time depends on your PC, resolution and video length: without an NVIDIA card, analyse short clips only. On a 4-core test PC without one, each second of video took more than 5 minutes, so a full match is not practical. Pizarra shows the time left, keeps the PC awake and notifies you at the end.
3. Click **Open analysis** to watch the match. Use **Calibrate** to improve pitch coverage and **Review identities** to check player segments.
4. Choose **Report** to open the coach's report and download a PDF.

### How to record
High, steady camera (tripod or 5–6 m mast) on the touchline, level with the halfway line; pitch lines visible;
wide shot with little zoom; phone in landscape, 1080p.

### Limitations
Today Pizarra is useful for **watching the match with players marked, possession, team shape and moments to
review**. Per-player figures aren't reliable yet with a single amateur camera. What you should know (the
percentages are indicative: measured in our tests with 8 matches from different cameras; your video may differ, and
each analysis tells you its own):
- **Every figure says how far to trust it:** those marked **"beta"** are being tested, with no measured error. Today
  that's every per-player figure (distance, speed, sprints, passes) and team figures when the pitch is recognised in
  less than half of the video.
- **There's only data where the pitch lines are visible.** Depending on the camera, 25 %–80 % of the video. The rest
  doesn't count; the app warns you and you can improve it by marking a few points in "Calibrate".
- **The same player can be split into several segments** (8 to 18 with amateur cameras) when hidden or out of shot.
  With **"1-minute corrections"** (Players tab) you confirm who's who and the app joins those segments.
- **Shirt numbers** can be entered in Review identities. The offline OCR reader suggests numbers under Review identities. Check each suggestion against the video before adding it.
- **The ball** is often lost (small, hidden or in the air): it's located in 35–45 % of frames and the rest is
  interpolated.
- **Cameras that work worse:** very low, handheld, heavily zoomed, or grass where the lines can't be seen.
- **TV broadcasts:** they work, but camera cuts and replays interrupt the data.

- CUDA acceleration is experimental. Set `PIZARRA_DEVICE=cpu` before launch to force CPU use. Apple-specific Core ML and MLX features are unavailable.

### How to help

Read [How to contribute](CONTRIBUTING.md). Please leave player names and private footage out of public issues.

### Legal notice and licence

[AGPL-3.0](LICENSE) · [Legal notice](LEGAL.md) · [Privacy](PRIVACY.md) · [Model sources](MODELOS.md)

### Author and contact

**aulafy.net** · learntouseai@gmail.com (feedback subject “Pizarra feedback”)
