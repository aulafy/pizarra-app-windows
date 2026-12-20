# Build your own Pizarra

On Windows x64, install [uv](https://github.com/astral-sh/uv) on PATH. Extract the source and run `Pizarra.cmd` from the project root. It installs Python 3.12 and creates a local virtual environment.

To build the optional launcher from PowerShell, run

```powershell
& "$env:WINDIR/Microsoft.NET/Framework64/v4.0.30319/csc.exe" /nologo /target:exe /out:Pizarra.exe .\windows\Pizarra.cs
```

See the [Windows workflow](.github/workflows/windows.yml) for packaging and tests. The release includes uv under its [MIT licence](windows/uv-LICENSE-MIT.txt).
