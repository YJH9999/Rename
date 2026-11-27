param(
    [string]$Version = "2.0.0",
    [switch]$SkipTests,
    [switch]$SkipInno,
    [switch]$NoBootstrap
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$Python = Join-Path $Root ".venv\Scripts\python.exe"

if (-not (Test-Path $Python)) {
    if ($NoBootstrap) {
        # CI installs dependencies into the active interpreter instead of a new empty venv.
        $Python = (Get-Command python).Source
    } else {
        & python -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw "Unable to create virtual environment." }
    }
}
if (-not $NoBootstrap) {
    & $Python -m pip install --disable-pip-version-check -r requirements-dev.txt
    if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }
}
if (-not $SkipTests) {
    & $Python -m pytest
    if ($LASTEXITCODE -ne 0) { throw "Tests failed; packaging stopped." }
    & $Python -m compileall -q src launcher.py tests
    if ($LASTEXITCODE -ne 0) { throw "Python compile check failed." }
}
if (-not (Test-Path "src\rename_app\resources\icon.ico")) {
    & $Python scripts\generate_icon.py
    if ($LASTEXITCODE -ne 0) { throw "Icon generation failed." }
}

& $Python -m PyInstaller --noconfirm --clean packaging\Rename.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed." }
$MainExe = Join-Path $Root "dist\Rename\Rename.exe"
if (-not (Test-Path $MainExe)) { throw "Main executable was not created: $MainExe" }
$InternalFiles = Get-ChildItem "dist\Rename\_internal" -Recurse -File
if ($InternalFiles.Count -lt 10) { throw "The onedir dependency folder is incomplete." }
Write-Host "onedir build complete: $MainExe ($($InternalFiles.Count) internal files)"

if ($SkipInno) { return }
$Compiler = Get-Command ISCC.exe -ErrorAction SilentlyContinue
$Candidates = @(
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
    "C:\Program Files\Inno Setup 6\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
)
if ($Compiler) {
    $ISCC = $Compiler.Source
} else {
    $ISCC = $Candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $ISCC) {
    throw "Inno Setup 6 was not found. Install it from https://jrsoftware.org/isinfo.php or use -SkipInno."
}
& $ISCC "/DAppVersion=$Version" installer\Rename.iss
if ($LASTEXITCODE -ne 0) { throw "Installer compilation failed." }

$Hashes = Get-ChildItem release -Filter "Rename-Setup-*.exe" | Sort-Object Name | ForEach-Object {
    "$((Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant())  $($_.Name)"
}
[System.IO.File]::WriteAllLines((Join-Path $Root "release\SHA256SUMS.txt"), $Hashes, [System.Text.UTF8Encoding]::new($false))
Write-Host "Installer and SHA256 checksums were written to the release directory."
