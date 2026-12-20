# What's new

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
