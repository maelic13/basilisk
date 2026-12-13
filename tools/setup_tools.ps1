<#
.SYNOPSIS
    Stage Colosseum CLI, fastchess and the UHO book.

.DESCRIPTION
    Makes the Basilisk tuning toolchain fully self-contained inside the repo.
    Run this once after cloning.  Downloaded/cloned tools and local opening
    books under tools/ are gitignored.

    After this script:
      - tools/bin/colosseum-cli.exe     (exact pinned release and SHA-256)
      - tools/bin/fastchess.exe         (downloaded from GitHub)

    SPRT / SPSA / gauntlet default to the UHO opening book at
    tools\books\UHO_Lichess_4852_v1.epd (repo-local, gitignored like all books
    under tools/books/). Get it from github.com/official-stockfish/books; a
    backup copy should be kept outside the repo so an accidental delete of one
    location does not break dev. Pass -Book to override with any .pgn/.epd.
    Datagen is deliberately NOT switched to UHO -- training-data generation wants
    a diverse/representative book (e.g. beast_seed.epd), not a deliberately
    unbalanced one.

    Then build a test binary: ./tools/build_test.ps1 -Suffix <s> -Flavor Release

.PARAMETER FastchessTag
    GitHub release tag to download. Default "v1.8.0-alpha", a pinned
    Basilisk harness runner after the Windows process-affinity fix in v1.7.0.

.EXAMPLE
    ./tools/setup_tools.ps1
#>
param(
    [string]$FastchessTag = "v1.8.0-alpha",
    [string]$BookSource = "D:\chess\books"
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "..\harness_common.ps1")
$repoRoot = Split-Path -Parent $PSScriptRoot
$binDir   = Join-Path $PSScriptRoot "bin"
New-Item -ItemType Directory -Force -Path $binDir | Out-Null

# ---- 1. Colosseum CLI, exact release pin -----------------------------------
$colosseumPinPath = Join-Path $PSScriptRoot "colosseum\colosseum.pin.json"
$colosseumExe = Join-Path $binDir "colosseum-cli.exe"
$pin = Get-ColosseumPin -PinPath $colosseumPinPath
$stageColosseum = -not (Test-Path -LiteralPath $colosseumExe)
if (-not $stageColosseum) {
    try {
        Assert-ColosseumCli -Path $colosseumExe -PinPath $colosseumPinPath | Out-Null
        Write-Host "Colosseum CLI already present at the pinned hash."
    } catch {
        Write-Warning $_.Exception.Message
        $stageColosseum = $true
    }
}
if ($stageColosseum) {
    if (-not $pin.archive.url -or -not $pin.archive.sha256) {
        throw "$colosseumPinPath has no downloadable archive and digest."
    }
    $stageDir = Join-Path ([IO.Path]::GetTempPath()) ("basilisk-colosseum-" + [guid]::NewGuid())
    New-Item -ItemType Directory -Path $stageDir | Out-Null
    try {
        $archive = Join-Path $stageDir $pin.archive.asset
        Invoke-WebRequest -Uri $pin.archive.url -OutFile $archive
        $archiveSha = Get-HarnessSha256 $archive
        if ($archiveSha -ne $pin.archive.sha256) {
            throw "Colosseum archive SHA-256 mismatch: expected $($pin.archive.sha256), got $archiveSha."
        }
        $extract = Join-Path $stageDir "extract"
        Expand-Archive -LiteralPath $archive -DestinationPath $extract
        $found = @(Get-ChildItem -LiteralPath $extract -Recurse -Filter colosseum-cli.exe -File)
        if ($found.Count -ne 1) { throw "Expected one colosseum-cli.exe in the pinned archive, found $($found.Count)." }
        if ((Get-HarnessSha256 $found[0].FullName) -ne $pin.sha256) {
            throw "Extracted Colosseum CLI does not match the executable pin."
        }
        Copy-Item -LiteralPath $found[0].FullName -Destination $colosseumExe -Force
    } finally {
        if (Test-Path -LiteralPath $stageDir) { Remove-Item -LiteralPath $stageDir -Recurse -Force }
    }
    Assert-ColosseumCli -Path $colosseumExe -PinPath $colosseumPinPath | Out-Null
    Write-Host "Colosseum CLI staged at the pinned hash."
}

# ---- 2. Opening book --------------------------------------------------------
$booksDir = Join-Path $PSScriptRoot "books"
New-Item -ItemType Directory -Force -Path $booksDir | Out-Null
$bookName = "UHO_Lichess_4852_v1.epd"
$bookTarget = Join-Path $booksDir $bookName
if (-not (Test-Path -LiteralPath $bookTarget)) {
    $bookSourcePath = Join-Path $BookSource $bookName
    if (-not (Test-Path -LiteralPath $bookSourcePath)) {
        throw "Opening book not found at $bookSourcePath; pass -BookSource."
    }
    Copy-Item -LiteralPath $bookSourcePath -Destination $bookTarget
    Write-Host "Opening book staged: $bookTarget"
}

# ---- 3. fastchess -----------------------------------------------------------
$fastchessExe = Join-Path $binDir "fastchess.exe"
$downloadFastchess = -not (Test-Path $fastchessExe)
if (Test-Path $fastchessExe) {
    try {
        $info = Assert-AffinityFastchess -Path $fastchessExe
        Write-Host "fastchess already present: $($info.Text)"
        Write-Host "  Existing compatible runner retained (version is recorded per match)."
    } catch {
        Write-Warning $_.Exception.Message
        Write-Host "  Replacing incompatible runner with $FastchessTag."
        $downloadFastchess = $true
    }
}
if ($downloadFastchess) {
    Write-Host "Downloading fastchess ($FastchessTag)..."

    $apiUrl = if ($FastchessTag -eq "latest") {
        "https://api.github.com/repos/Disservin/fastchess/releases/latest"
    } else {
        "https://api.github.com/repos/Disservin/fastchess/releases/tags/$FastchessTag"
    }

    $release = Invoke-RestMethod -Uri $apiUrl `
        -Headers @{ Accept = "application/vnd.github.v3+json" }

    # Find the Windows x86-64 zip asset
    $asset = $release.assets |
        Where-Object { $_.name -like "*windows-x86-64*" } |
        Select-Object -First 1

    if (-not $asset) {
        throw "No windows-x86-64 asset found in fastchess release $($release.tag_name). " +
              "Download manually to tools/bin/fastchess.exe."
    }

    $zipPath = Join-Path $binDir "fastchess.zip"
    Write-Host "  Downloading $($asset.name) from $($release.tag_name)..."
    Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $zipPath
    if ($asset.digest -match '^sha256:(?<hash>[0-9a-fA-F]{64})$') {
        $actualHash = (Get-FileHash $zipPath -Algorithm SHA256).Hash
        if ($actualHash -ne $Matches['hash']) {
            throw "fastchess archive SHA-256 mismatch: expected $($Matches['hash']), got $actualHash"
        }
        Write-Host "  Archive SHA-256 verified."
    }
    Write-Host "  Extracting..."
    $extractDir = Join-Path ([System.IO.Path]::GetTempPath()) ("basilisk-fastchess-" + [guid]::NewGuid())
    New-Item -ItemType Directory -Path $extractDir | Out-Null
    try {
        Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force
        $extracted = @(Get-ChildItem -LiteralPath $extractDir -Recurse -Filter "fastchess.exe" -File)
        if ($extracted.Count -ne 1) {
            throw "Expected one fastchess.exe in $($asset.name), found $($extracted.Count)."
        }
        Copy-Item -LiteralPath $extracted[0].FullName -Destination $fastchessExe -Force
    } finally {
        Remove-Item -LiteralPath $extractDir -Recurse -Force -ErrorAction SilentlyContinue
        Remove-Item -LiteralPath $zipPath -Force -ErrorAction SilentlyContinue
    }

    if (-not (Test-Path $fastchessExe)) {
        throw "fastchess.exe not found in tools/bin/ after extraction. " +
              "Check zip contents and extract manually."
    }
    $ver = & $fastchessExe --version 2>&1 | Select-Object -First 1
    Write-Host "  Done: $ver"
    Assert-AffinityFastchess -Path $fastchessExe | Out-Null
}

# ---- Done -------------------------------------------------------------------
Write-Host ""
Write-Host "============================================================"
Write-Host "  Toolchain setup complete."
Write-Host ""
Write-Host "  Next steps:"
Write-Host "    1. Build a test binary:"
Write-Host "         ./tools/build_test.ps1 -Suffix <s>"
Write-Host "    2. Run a guarded match through Colosseum:"
Write-Host "         ./tools/colosseum.ps1 -Mode match -EngineA <a> -EngineB <b> -ExpectBench <a>,<b> -Dir <dir>"
Write-Host "    3. Run an SPSA tune through Colosseum:"
Write-Host "         ./tools/spsa_colosseum.ps1 (tools/spsa_configs/README.md)"
Write-Host "============================================================"
