# Pizarra for Windows releases

[VERSION](VERSION) is the source of truth for the library footer, executable product version and GitHub tag. The tag adds a leading `v`.

| Example | Channel |
| --- | --- |
| `0.9.5-win.2` | Second preview of 0.9.5 |
| `0.9.5` | Stable release |
| `0.9.6` | Patch for backwards-compatible fixes |
| `0.10.0` | Minor release for new features |
| `1.0.0` | First stable major version |

Increment the preview number for each build of a given version. After publishing a stable release, start previews on a higher version. Never reuse a published tag.

## Publish from GitHub

1. Update `VERSION` and add a matching first heading such as `## 0.9.5-win.3` in [CHANGELOG.md](CHANGELOG.md). Write the release notes in English. Update the version shown in the README.
2. Merge the changes into `main`. Push and pull request builds only test and package the app.
3. Open [Actions → Windows](https://github.com/aulafy/pizarra-app-windows/actions/workflows/windows.yml), choose **Run workflow**, select **main**, tick **Publish VERSION** and run it.
4. Check [Releases](https://github.com/aulafy/pizarra-app-windows/releases). The workflow publishes the tested ZIP and SHA256SUMS.txt. Preview tags are marked as pre-releases. If main moves during the build, rerun from the new tip.

To verify a download in PowerShell, compare the output of `Get-FileHash .\Pizarra-Windows-x64.zip -Algorithm SHA256` with SHA256SUMS.txt. To roll back, keep your data backed up and extract the previous release into a separate folder.
