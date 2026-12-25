# What's new

## Next version (not released yet)

- **The ball is the one that moves:** the penalty spot, a mark on the grass or a spare ball by the touchline no longer count as the ball. In 6 amateur matches they were between 11 and 51% of the candidates. The ball is now located for less time than before, because part of it was false. In a match with a spare ball in view, 11 plays it used to hide showed up. For kicks from a standing ball, the last second is kept. Measured on a Mac with the same code. A ball from another game moving by the touchline, or a boot, can still be mistaken for it.

## 0.12.0-win.3

- **Fewer false boxes:** boxes that are wide and low almost all the time are dropped: floodlights, fences and seated people (up to 2.4% of detections in one amateur match, without losing any of the 110 players checked). A player only seen lying on the ground, for a few frames, can be dropped too, and people standing by the touchline can still count as players.
- **Cleaner passes and turnovers:** with the teams corrected in win.2, in 10 minutes of an amateur match the shirts agree with the pass or turnover in 18 of 24 plays; before, 12 of 22. It is a single match checked by eye, on a Mac with the same code: still beta.
- **Easier to download:** the newest version now shows as Latest on GitHub, with a direct link in the README.

Download Pizarra-Windows-x64.zip and extract it to a new folder. Back up your library first. Open Pizarra.exe and download the models. Without an NVIDIA card, analyse short clips only: on a 4-core test PC, each second of video took more than 5 minutes. GPU speed and a complete 90-minute match on a Windows 11 PC have not been verified yet.

## 0.12.0-win.2

- **Every player on the right team:** Pizarra looks at each person's shirt every 0.4 s, recognises that the same shirt in sun and in shade belongs to one team, and cuts the track if it jumps to an opponent when players cross. On 1,167 hand-labelled crops from 9 videos, correct team went from 81.7% to 98.2%, and crops given to the opponent from 18.3% to 1.1%. Measured on a Mac with the same code. With near-identical kits (white against pale yellow) it still gets 5–9% wrong, and the app now tells you to review the teams. For matches you already analysed, press **Update figures**: it takes minutes and keeps your names and corrections.
- **No repeated players:** sometimes the same person carried two boxes at once and counted twice in metres and in the number of players (0.7–1.4% of detections in four amateur matches).
- **Box entries counted once:** a rebound, or a second with the ball unclaimed, no longer counts as another entry. In three amateur test matches the total went from 54 to 45.
- **Rating of calibrations with marked images:** no longer "doubtful" when your marks, the background and the lines agree.

Download Pizarra-Windows-x64.zip and extract it to a new folder. Back up your library first. Open Pizarra.exe and download the models. Without an NVIDIA card, analyse short clips only: on a 4-core test PC, each second of video took more than 5 minutes. GPU speed and a complete 90-minute match on a Windows 11 PC have not been verified yet.

## 0.12.0-win.1

- **Closer distances and speeds:** with a low camera, a slight wobble in the box of a far-away player was added up as metres run. Pizarra now takes into account how much a pixel is worth in each part of the pitch. In a test with real player paths from a professional match, seen through a simulated camera 3.6 m high, the excess distance fell from 19–48% to 2–10%, depending on the wobble. It has not been checked against GPS yet. For matches you already analysed, press **Update figures**.
- **Calibrate by marking 2 or 3 frames:** if the camera pans and zooms from one spot, Pizarra recognises the background (trees, stands, houses) to know where it is looking, corrects lens curvature and works out the pitch size. In 10 minutes of an amateur match, marking 2 frames, the median error on a third one was 0.3 to 0.8 m, with single points several metres off on the far side.
- **Zone control map (beta)** in the match and the report.
- **Picks up where it left off** after a power cut, from the last save (every 5 minutes).
- **Pitch warning:** the calibration score now also counts the circle and arcs, and subtracts lucky hits. Some matches rated good will now be doubtful or poor.

Download Pizarra-Windows-x64.zip and extract it to a new folder. Back up your library first. Open Pizarra.exe and download the models. Without an NVIDIA card, analyse short clips only: on a 4-core test PC, each second of video took more than 5 minutes. GPU speed and a complete 90-minute match on a Windows 11 PC have not been verified yet.

## 0.11.0-win.4

**Important fix.** In the previous 0.10 and 0.11 previews, distances, speeds and possession could come out empty or zero, because Pizarra analyses 1 of every 2 frames by default and counted the frames in between as missing. Matches you already analysed don't need to be redone: open them and press **Update figures**, which rebuilds them in minutes.

- **Pass options (experimental):** in Review passes, a mini pitch shows the teammates available when the ball was released and the chance each pass had of arriving.

Download Pizarra-Windows-x64.zip and extract it to a new folder. Back up your library first. Open Pizarra.exe and download the models. Without an NVIDIA card, analyse short clips only: on a 4-core test PC, each second of video took more than 5 minutes. GPU speed and a complete 90-minute match on a Windows 11 PC have not been verified yet.

## 0.11.0-win.3

**Pizarra is under continuous development.** This unsigned preview helps you check whether a change worked.

- **Compare two periods:** in the Summary tab, pick a team and two windows in minutes (first and second half by default). See possession, passes, turnovers, width, depth and metres per minute side by side, with the change. Pizarra warns when one period has much less data, and reminds you that a difference does not prove the cause.
- **Keyboard:** choose calibration points with Enter, and the focus outline now shows on the Ask the match box. Screen readers name each match thumbnail Open analysis.
- **English:** the intensity chart and the pace note in the Summary are now fully translated.

Download Pizarra-Windows-x64.zip and extract it to a new folder. Back up your library first. Open Pizarra.exe and download the models. Without an NVIDIA card, analyse short clips only: on a 4-core test PC, each second of video took more than 5 minutes. GPU speed and a complete 90-minute match on a Windows 11 PC have not been verified yet.

## 0.11.0-win.2

**Pizarra is under continuous development.** This unsigned preview explains every empty figure.

- **No unexplained gaps:** when metres per minute, high intensity or sprints are missing in the report or the summary, Pizarra says why. Width and depth say what share of the time they come from, and the m/min dash in the player table explains the one-minute rule.
- **Tactical moments:** see how many you have reviewed; your votes tell us which alerts help.
- **Exports:** the pass review CSV opens in columns in Spanish Excel, like the other exports.
- **Screen readers:** the team and player name fields now have names.
- **Fixes:** model evaluation counts corners and other named points again; no console error when a match has no commentary.

Download Pizarra-Windows-x64.zip and extract it to a new folder. Back up your library first. Open Pizarra.exe and download the models. Without an NVIDIA card, analyse short clips only: on a 4-core test PC, each second of video took more than 5 minutes. GPU speed and a complete 90-minute match on a Windows 11 PC have not been verified yet.

## 0.11.0-win.1

**Pizarra is under continuous development.** This unsigned preview brings the Windows app up to date with the latest Pizarra.

- **Match library:** upload a match recorded in several files, see the time left, cancel an analysis, and keep the previous results if a new analysis fails. Pizarra warns you before you run out of disk space.
- **Your corrections are safer:** one shared notebook for passes, player notes and team plans, with a daily backup on your PC and automatic recovery.
- **New pages:** review teams, follow the season, and check passes one by one against the video.
- **Guided calibration,** highlight videos, and one-file match export to open a match on another computer.
- **Clearer figures:** possession and player data say how much of the video they cover.
- **Windows fixes:** folders with accents or other non-English characters, PCs without the Visual C++ runtime, libraries renewed when you update, model downloads that resume after a dropped connection or a new PC’s missing certificates, opening Pizarra twice, a busy local port, the PC going to sleep during a long analysis, files held by other programs, PDF reports on slow drives, and questions about a match.

Download Pizarra-Windows-x64.zip and extract it to a new folder. Back up your library first. Open Pizarra.exe and download the models. Without an NVIDIA card, analyse short clips only: on a 4-core test PC, each second of video took more than 5 minutes. GPU speed and a complete 90-minute match on a Windows 11 PC have not been verified yet.

## 0.10.0-win.2

- Improve contrast for shirt suggestions, team selection and coach notes. Use Check frame under Review identities to inspect a number before adding it.
- Show a continuous-development notice in the library and include it automatically in future release notes.
- Includes the experimental local shirt reader and CUDA selection from preview 1. GPU speed and full-match operation on Windows 11 have not been verified.

Download Pizarra-Windows-x64.zip and extract it to a new folder. Back up your library first. Open Pizarra.exe and download the models. This is an unsigned preview.

## 0.10.0-win.1

**Pizarra is under continuous development.** This unsigned Windows preview includes experimental features.

- Check offline shirt number suggestions in Review identities. The reader uses local PP-OCRv4 recognition and requires agreement across multiple frames. Unconfirmed suggestions do not change statistics.
- Experimental CUDA selection for compatible NVIDIA PCs with a CPU fallback during setup and device checks. Hardware performance and a complete Windows 11 match remain unverified.
- Shared Pizarra logo, coach’s quick guide and a local full-match acceptance tool.

Extract Pizarra-Windows-x64.zip into a new writable folder and run Pizarra.exe. Keep your previous folder and back up your data before upgrading. Initial setup requires internet.

## 0.9.5-win.2

- The match library and the Windows executable now identify the exact preview build.
- Windows packages include a versioned release history. Each release provides a SHA-256 checksum and passes the Windows and Edge checks before publication.

Download **Pizarra-Windows-x64.zip**, extract it into a writable folder and open **Pizarra.exe**. This unsigned preview requires internet during setup. Back up your previous folder before upgrading. Keep the old folder to retain your local match library.

## 0.9.5-win.1

- Local CPU analysis and a Windows launcher based on [Pizarra for Mac](https://github.com/aulafy/pizarra-app-mac/tree/d69352b3ec74ba513f26ce568789ee8a5b6c9280).
- Review player identities by time interval and export individual reviews.
- English interface and coach reports.
