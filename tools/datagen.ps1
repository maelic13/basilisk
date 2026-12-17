<#
.SYNOPSIS
    Generate a self-play PGN dataset for Texel tuning (Step 2.3).

.DESCRIPTION
    Runs self-play between two copies of the given engine at a fixed node
    limit through the pinned colosseum-cli (`tournament run`, round robin, one
    game per opening), collecting a large PGN file suitable for
    tools\texel\extract.py. The runner writes its games into a run directory
    beside the output PGN (<OutputPgn>.run, or <OutputPgn>.run-<stamp> for a
    registered append), whose games.pgn becomes the output PGN or is appended
    to it. The output PGN is tools\texel\data\selfplay.pgn (or -OutputPgn).
    Existing output is refused by default: fixed-node self-play is deterministic,
    so an accidental append mostly adds duplicates. Use -AllowAppend only for an
    intentionally registered multi-pass dataset.

    A provenance manifest is written beside the PGN before the runner starts
    and completed with the output hash after success.

    Refused before games start: a book with fewer openings than -Rounds (a
    wrap replays games), and a Basilisk binary whose build manifest is missing,
    hashes a different binary, records a dirty tree or no bench. Audited after
    the run: the game count against the plan and every [Termination]; any
    ending other than normal (an illegal move, a crash, a stall, a time loss)
    marks the manifest failed and the run exits non-zero. The [FEN] headers in
    game order are hashed as opening_sequence_sha256.

    Adjudication is OFF by default, so games end only naturally: checkmate,
    stalemate, threefold, fifty-move or insufficient material. Step 5.9.11 needs
    this. BAS-E10 and BAS-E11 traced a corpus defect to exactly this setting --
    resign at 600 cp truncates every decisive game long before a mating ending,
    so the Texel corpus contained no bare-king positions at all and the fit was
    free to destroy mate-drive and king-safety behaviour at no measured cost.
    Pass -Adjudication standard only for a deliberately registered compatibility
    experiment; it enables draw 40/8/10 cp and two-sided resign 600 cp over 3 moves. Precedent
    that natural termination works: the 2026-08-12 oracle round robin ran with every
    adjudication off and produced 1,919 checkmates in 2,400 games.

    Games are much longer with it off. Budget roughly 2-3x the wall time per
    round, and expect the deep_endgame phase bucket to fill for the first time.

.PARAMETER Suffix
    Engine binary suffix. Looks for
    tools\test_engines\basilisk-<Suffix>-pext-pgo.exe.
    Build with:  .\tools\build_test.ps1 -Suffix <Suffix>
    Ignored when -EnginePath is given, but still used to name the manifest.

.PARAMETER EnginePath
    Explicit path to ANY UCI engine, overriding the Suffix lookup. Added for the
    5.9.11 label-source experiment, which needs a non-Basilisk engine to produce
    the game outcomes.

    Labels are game RESULTS either way. This does not make the run an evaluation
    oracle -- the failure recorded in BAS-E11 came from fitting Stockfish's
    static SCORES, which is a different thing entirely and stays forbidden.

.PARAMETER Rounds
    Number of distinct openings/games. Datagen uses one game per opening:
    both engine processes run the same binary, so a color-swapped repeat is
    bit-identical and contributes no positions after extraction deduplication.

.PARAMETER Nodes
    Node limit per move. Default 8000 (fast, diverse). Values 5000-12000 add
    variety; combine multiple runs with different nodes for the train split.

.PARAMETER Hash
    Hash table size per engine in MB. Default 16 (small enough to keep per-game
    state mostly cache-hot at this node count).

.PARAMETER Concurrency
    Parallel games. Default: logical CPU count minus 1 (leave one core free).

.PARAMETER OutputPgn
    Path for the output PGN file. Existing output is refused unless
    -AllowAppend is explicit.
    Default: tools\texel\data\selfplay.pgn

.PARAMETER Book
    Opening book PGN/EPD. Required: a Texel corpus's book is part of its
    registered composition (tools/texel/HANDBOOK.md). There is no default; the
    old one, SuperGM_4mvs.pgn, collapsed 200k games into 31,880 positions.

.PARAMETER BookFormat
    Opening book format: pgn or epd. Default: pgn. The runner reads the format
    from the file's extension, so the two must agree.

.PARAMETER Seed
    The run's seed (colosseum-cli --seed), which orders the openings. Default: 42.

.PARAMETER CliPath
    The staged colosseum-cli. Default: tools\bin\colosseum-cli.exe, checked
    against tools\colosseum\colosseum.pin.json.

.PARAMETER AllowAppend
    Explicitly allow appending to an existing PGN. Off by default.

.PARAMETER PreflightOnly
    Validate inputs and print the registered run without starting the runner.

.EXAMPLE
    # Build the base binary first, then generate data
    .\tools\build_test.ps1 -Suffix phase2-base
    .\tools\datagen.ps1 -Suffix phase2-base -Rounds 30000

.EXAMPLE
    # Second pass with a different node count (more variety)
    .\tools\datagen.ps1 -Suffix phase2-base -Rounds 15000 -Nodes 5000
#>
param(
    [Parameter(Mandatory)][string]$Suffix,
    [int]   $Rounds      = 30000,
    [int]   $Nodes       = 8000,
    [int]   $Hash        = 16,
    [int]   $Concurrency = 0,        # 0 = auto (logical CPUs - 1)
    [string]$OutputPgn   = "",
    [string]$Book        = "",
    [ValidateSet("pgn", "epd")]
    [string]$BookFormat  = "pgn",
    [int]   $Seed        = 42,
    [ValidateSet("standard", "none")]
    [string]$Adjudication = "none",
    [string]$EnginePath  = "",
    [switch]$AllowAppend,
    [switch]$PreflightOnly,
    [string]$CliPath = "$PSScriptRoot\bin\colosseum-cli.exe",
    [string]$PinPath = "$PSScriptRoot\colosseum\colosseum.pin.json"
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot '..\harness_common.ps1')

$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot

try {
    # ---- Defaults resolved relative to repo root ----
    if (-not $Book)          { throw "-Book is required: name the registered book (tools/texel/HANDBOOK.md); there is no default." }
    if (-not $OutputPgn)     { $OutputPgn     = "$PSScriptRoot\texel\data\selfplay.pgn" }

    # PowerShell names are case-insensitive: $enginePath IS $EnginePath, so
    # whether a foreign engine was named is captured before it is overwritten.
    $foreignEngine = [bool]$EnginePath
    $enginePath = if ($EnginePath) { $EnginePath }
                  else { "$PSScriptRoot\test_engines\basilisk-$Suffix-pext-pgo.exe" }

    foreach ($p in @($Book, $enginePath)) {
        if (-not (Test-Path $p)) { throw "Not found: $p" }
    }
    $enginePath    = (Resolve-Path $enginePath).Path
    $Book          = (Resolve-Path $Book).Path
    if ([IO.Path]::GetExtension($Book).TrimStart('.').ToLowerInvariant() -ne $BookFormat) {
        throw "-BookFormat $BookFormat does not match $Book; the runner reads the format from the extension."
    }
    $cli = Assert-ColosseumCli -Path $CliPath -PinPath $PinPath
    # System.IO resolves relative paths against the process working directory,
    # which PowerShell's Push-Location does not update. Anchor explicitly to
    # the repository so `tools\...` can never escape to the parent directory.
    $OutputPgn = if ([IO.Path]::IsPathFullyQualified($OutputPgn)) {
        [IO.Path]::GetFullPath($OutputPgn)
    } else {
        [IO.Path]::GetFullPath((Join-Path $repoRoot $OutputPgn))
    }
    $manifestPath  = "$OutputPgn.manifest.txt"
    # Each run keeps the runner's own run directory beside the PGN it feeds.
    $runDir = if ($AllowAppend -and (Test-Path -LiteralPath $OutputPgn)) {
        "$OutputPgn.run-$((Get-Date).ToUniversalTime().ToString('yyyyMMddHHmmss'))"
    } else { "$OutputPgn.run" }
    if (Test-Path -LiteralPath $runDir) {
        throw "Run directory already exists: $runDir. Preserve or move it with its PGN before starting."
    }
    $engineManifest = [IO.Path]::ChangeExtension($enginePath, ".manifest.txt")

    # A Basilisk test binary must carry its build manifest -- that is how a
    # corpus is traced back to a revision and a clean tree. A foreign engine
    # supplied via -EnginePath has no such manifest; its provenance is the
    # sha256 and self-reported id name recorded in the manifest instead.
    if (-not $foreignEngine -and -not (Test-Path -LiteralPath $engineManifest)) {
        throw "Engine manifest not found: $engineManifest. Build the datagen engine with tools\build_test.ps1."
    }
    # A Basilisk engine is registered by its build manifest: the binary must
    # be the one the manifest hashed, from a clean tree, with a recorded bench.
    if (-not $foreignEngine) {
        $m = @{}
        foreach ($line in Get-Content -LiteralPath $engineManifest) {
            if ($line -match '^\s*([A-Za-z0-9_]+):\s*(.*)$') { $m[$Matches[1]] = $Matches[2].Trim() }
        }
        $actualSha = (Get-FileHash -LiteralPath $enginePath -Algorithm SHA256).Hash
        if ($m['binary_sha256'] -ne $actualSha) {
            throw "Unregistered binary: $enginePath hashes $actualSha, its manifest says $($m['binary_sha256'])."
        }
        if ($m['dirty_diff'] -ne 'clean') {
            throw "Unregistered binary: $enginePath was built from uncommitted changes."
        }
        if (-not $m['bench']) {
            throw "Unregistered binary: $engineManifest records no bench."
        }
    }

    if ((Test-Path -LiteralPath $OutputPgn) -and -not $AllowAppend) {
        throw "Output already exists: $OutputPgn. Move/remove it for a fresh dataset, or pass -AllowAppend for an intentional registered append."
    }
    if ((Test-Path -LiteralPath $manifestPath) -and -not $AllowAppend) {
        throw "Manifest already exists: $manifestPath. Preserve or move it with its PGN before starting a fresh dataset."
    }
    if ($AllowAppend -and ((Test-Path -LiteralPath $OutputPgn) -xor
                           (Test-Path -LiteralPath $manifestPath))) {
        throw "Registered append requires both the existing PGN and its manifest (or neither)."
    }
    if ($AllowAppend -and (Test-Path -LiteralPath $manifestPath)) {
        $priorStatus = Get-Content -LiteralPath $manifestPath |
            Where-Object { $_ -match '^status:\s+' } | Select-Object -Last 1
        if (($priorStatus -replace '^status:\s+', '').Trim() -ne 'complete') {
            throw "Cannot append to a dataset whose prior manifest is not complete: $manifestPath"
        }
    }
    $existingGames = 0
    if ($AllowAppend -and (Test-Path -LiteralPath $OutputPgn)) {
        $rg = Get-Command rg -ErrorAction SilentlyContinue
        if ($rg) {
            $countText = (& $rg.Source --count '^\[Event ' -- $OutputPgn 2>$null | Select-Object -First 1)
            if ($LASTEXITCODE -le 1 -and $countText) {
                $existingGames = [int64]($countText.Trim())
            }
        }
        if ($existingGames -eq 0) {
            $existingGames = (Select-String -LiteralPath $OutputPgn -Pattern '^\[Event ').Count
        }
    }

    # ---- Diversity guard ----------------------------------------------------
    # Self-play between two identical engines at a fixed node limit is
    # DETERMINISTIC: a given opening always yields the same game. So the number
    # of DISTINCT games is capped by the number of distinct openings in the
    # book, NOT by -Rounds. Running -Rounds far above the opening count just
    # replays the same handful of games (e.g. 300k rounds over a 6.5k-opening
    # book produced only ~1.5k distinct games -> a near-useless tuning set).
    # Use a large, diverse book (the sampled beast_seed.epd, ~100k+ positions);
    # add variety with extra passes at a DIFFERENT -Nodes value if needed.
    $openingCount = 0
    $rg = Get-Command rg -ErrorAction SilentlyContinue
    if ($rg) {
        $pattern = if ($BookFormat -eq "epd") { '\S' } else { '^\[Event ' }
        $countText = (& $rg.Source --count $pattern -- $Book 2>$null | Select-Object -First 1)
        if ($LASTEXITCODE -le 1 -and $countText) {
            $openingCount = [int64]($countText.Trim())
        }
    }
    if ($openingCount -eq 0) {
        if ($BookFormat -eq "epd") {
            $openingCount = (Get-Content -LiteralPath $Book | Where-Object { $_.Trim() }).Count
        } else {
            $openingCount = (Select-String -LiteralPath $Book -Pattern '^\[Event ').Count
        }
    }
    # A book that wraps replays openings, and identical engines at fixed nodes
    # replay each such game move for move: refused, not warned about.
    if ($openingCount -gt 0 -and $Rounds -gt $openingCount) {
        throw ("Book wrap: the book has {0:N0} openings and -Rounds is {1:N0}; deterministic self-play would replay games. Use a larger book or fewer rounds." -f $openingCount, $Rounds)
    }

    # Datagen deliberately runs unpinned (--placement off) and oversubscribed:
    # games are node-limited, so a search decision cannot depend on placement
    # or speed, the scheduler lottery that biases clocked games cannot change a
    # single move or label here, and throughput is all that matters.
    # Auto concurrency: logical CPUs - 1, minimum 1
    if ($Concurrency -le 0) {
        $logical = [int]$env:NUMBER_OF_PROCESSORS
        if (-not $logical -or $logical -lt 1) { $logical = 1 }
        $Concurrency = [Math]::Max(1, $logical - 1)
    }

    # Ensure output directory exists
    $outDir = Split-Path -Parent $OutputPgn
    if ($outDir -and -not (Test-Path $outDir)) {
        New-Item -ItemType Directory -Force -Path $outDir | Out-Null
    }

    # One game per opening is sufficient. A -repeat color swap changes only
    # the A/B process names; both processes run the same deterministic binary,
    # so the moves, WDL label and extracted FENs are identical.
    $games = $Rounds
    Write-Host ""
    Write-Host "============================================================"
    Write-Host "  Basilisk Texel datagen — self-play"
    Write-Host "  Engine  : $enginePath"
    Write-Host "  Rounds  : $Rounds  ($games games)"
    Write-Host "  Nodes   : $Nodes per move"
    Write-Host "  Hash    : $Hash MB"
    Write-Host "  Conc.   : $Concurrency"
    Write-Host "  Book    : $(Split-Path $Book -Leaf) ($BookFormat)"
    Write-Host "  Seed    : $Seed"
    Write-Host "  Append  : $($AllowAppend.IsPresent)"
    Write-Host "  Output  : $OutputPgn"
    Write-Host "  Manifest: $manifestPath"
    Write-Host "============================================================"
    Write-Host ""

    if ($PreflightOnly) {
        Write-Host "Preflight only: inputs are valid; the runner was not started."
        return
    }

    $engineSha = (Get-FileHash -LiteralPath $enginePath -Algorithm SHA256).Hash
    $bookSha = (Get-FileHash -LiteralPath $Book -Algorithm SHA256).Hash
    # A foreign engine has no Basilisk build manifest, so there is no revision
    # to quote. Saying "unknown" is correct here and must not be confused with a
    # Basilisk run whose manifest went missing -- label_engine_* carries the
    # provenance for that case.
    $engineManifestSha = if (Test-Path -LiteralPath $engineManifest) {
        (Get-FileHash -LiteralPath $engineManifest -Algorithm SHA256).Hash
    } else { "n/a (foreign engine)" }
    $revision = if ($foreignEngine) { "n/a (foreign engine)" } else { "unknown" }
    if (Test-Path -LiteralPath $engineManifest) {
        $revisionLine = Get-Content -LiteralPath $engineManifest |
            Where-Object { $_ -match '^revision:\s+' } | Select-Object -First 1
        if ($revisionLine) { $revision = ($revisionLine -replace '^revision:\s+', '').Trim() }
    }
    $startedUtc = (Get-Date).ToUniversalTime().ToString('u')
    $appendMode = $AllowAppend.IsPresent.ToString().ToLowerInvariant()
    $commandLine = ".\tools\datagen.ps1 -Suffix $Suffix -Rounds $Rounds -Nodes $Nodes -Hash $Hash -Concurrency $Concurrency -Book `"$Book`" -BookFormat $BookFormat -OutputPgn `"$OutputPgn`" -Seed $Seed -Adjudication $Adjudication"
    if ($AllowAppend) { $commandLine += " -AllowAppend" }
    # The engine names itself. In a multi-arm label-source experiment the
    # manifest must be able to prove which engine produced which corpus.
    $engineIdName = try {
        ("uci`nquit`n" | & $enginePath 2>$null |
            Select-String -Pattern '^id name (.+)$' |
            Select-Object -First 1).Matches.Groups[1].Value
    } catch { "unknown" }
    if (-not $engineIdName) { $engineIdName = "unknown" }

    $adjManifest = if ($Adjudication -eq "standard") {
        "draw movenumber=40 movecount=8 score=10; resign movecount=3 score=600 twosided=true"
    } else {
        "NONE - natural terminations only (default)"
    }

    $manifestLines = @(
        "schema: datagen-v1"
        "status: running"
        "started_utc: $startedUtc"
        "command: $commandLine"
        "revision: $revision"
        "engine: $enginePath"
        "engine_sha256: $engineSha"
        "engine_manifest: $engineManifest"
        "engine_manifest_sha256: $engineManifestSha"
        "bench_contract: fixed-node labels; Threads=1"
        "book: $Book"
        "book_format: $BookFormat"
        "book_openings: $openingCount"
        "book_sha256: $bookSha"
        "rounds: $Rounds"
        "games_planned: $games"
        "games_existing: $existingGames"
        "games_cumulative_planned: $($existingGames + $games)"
        "games_per_opening: 1 (identical-engine color swap is redundant)"
        "nodes_per_move: $Nodes"
        "threads: 1"
        "hash_mb: $Hash"
        "concurrency: $Concurrency"
        "opening_order: random"
        "opening_seed: $Seed"
        "pgn_append: $appendMode"
        "adjudication: $adjManifest"
        "label_engine: $enginePath"
        "label_engine_sha256: $(Get-FileHash $enginePath -Algorithm SHA256 | ForEach-Object Hash)"
        "label_engine_id: $engineIdName"
        "runner: $($cli.Version)"
        "runner_sha256: $($cli.Sha256)"
        "run_directory: $runDir"
        "output_pgn: $OutputPgn"
    )
    if ($AllowAppend -and (Test-Path -LiteralPath $manifestPath)) {
        Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value @(
            ""
            "append_run: $startedUtc"
        )
        Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value $manifestLines
    } else {
        $manifestLines | Set-Content -LiteralPath $manifestPath -Encoding utf8
    }

    # Adjudication flags are assembled rather than inlined so that "none" omits
    # them entirely; passing a disabled rule is not the same thing.
    $adjArgs = @()
    if ($Adjudication -eq "standard") {
        $adjArgs = @(
            "--draw-adjudication", "--draw-move", "40", "--draw-moves", "8", "--draw-score-cp", "10",
            "--resign-adjudication", "--resign-moves", "3", "--resign-score-cp", "600"
        )
    }

    # One game per opening: round robin of two labels on one binary, one game
    # per encounter, one encounter a cycle. A colour-swapped repeat would be
    # the same game move for move.
    $runArgs = @(
        "tournament", "run", "--format", "round-robin", "--cycles", "$Rounds", "--games-per-pair", "1",
        "--engine", $enginePath, "--label", "A", "--engine", $enginePath, "--label", "B",
        "--option", "Hash=$Hash", "--option", "Threads=1", "--nodes", "$Nodes",
        "--book", $Book, "--book-order", "random", "--seed", "$Seed",
        "--concurrency", "$Concurrency", "--placement", "off", "--engine-processes", "per-slot",
        "--max-engine-faults", "0", "--dir", $runDir
    ) + $adjArgs
    Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value "runner_command: $($cli.Path) $($runArgs -join ' ')"
    & $cli.Path @runArgs
    $runExit = $LASTEXITCODE

    $runPgn = Join-Path $runDir "games.pgn"
    if ($runExit -ne 0 -or -not (Test-Path -LiteralPath $runPgn)) {
        Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value @(
            "status: failed"
            "runner_exit: $runExit"
            "finished_utc: $((Get-Date).ToUniversalTime().ToString('u'))"
        )
        throw "colosseum-cli exited with code $runExit; see $runDir."
    }
    # The run's PGN becomes the dataset, or is appended to it for a registered append.
    if ($AllowAppend -and (Test-Path -LiteralPath $OutputPgn)) {
        [IO.File]::AppendAllText($OutputPgn, "`n" + [IO.File]::ReadAllText($runPgn))
    } else {
        Copy-Item -LiteralPath $runPgn -Destination $OutputPgn
    }

    $pgnSha = (Get-FileHash -LiteralPath $OutputPgn -Algorithm SHA256).Hash
    $pgnBytes = (Get-Item -LiteralPath $OutputPgn).Length

    # Faults: a game count short of the plan, or any termination other than a
    # rules ending (a crash, a time loss at tc=inf, an illegal move, a stall),
    # fails the run. The realised opening sequence, the [FEN] headers in game
    # order, is hashed so that a rerun can be checked against it.
    $rgCmd = Get-Command rg -ErrorAction SilentlyContinue
    if (-not $rgCmd) { throw "ripgrep (rg) is needed to audit the PGN." }
    $gameCount = [int64]((& $rgCmd.Source --count '^\[Event ' -- $OutputPgn | Select-Object -First 1).Trim())
    $terminations = & $rgCmd.Source --no-filename -o -r '$1' '^\[Termination "([^"]+)"\]' -- $OutputPgn |
        Group-Object | Sort-Object Name
    $terminationText = ($terminations | ForEach-Object { "$($_.Name)=$($_.Count)" }) -join ", "
    $faults = ($terminations | Where-Object { $_.Name -ne 'normal' } | Measure-Object -Property Count -Sum).Sum
    if (-not $faults) { $faults = 0 }
    $fenLines = & $rgCmd.Source --no-filename '^\[FEN ' -- $OutputPgn
    $sequenceSha = [BitConverter]::ToString(
        [Security.Cryptography.SHA256]::Create().ComputeHash(
            [Text.Encoding]::UTF8.GetBytes(($fenLines -join "`n")))).Replace("-", "")
    $expectedGames = $existingGames + $games

    # Node budget: the runner's telemetry counts, per side, the moves that
    # reported their nodes and those over the --nodes budget. A side over it,
    # or one whose moves did not all report, fails the run: a fixed-node
    # dataset is only fixed-node if every search kept to the budget.
    $budget = Get-ColosseumNodeBudgetAudit -RunRecordPath (Join-Path $runDir 'run-record.json') -Nodes $Nodes
    $budgetProblems = @($budget.Problems)
    $auditLines = @(
        "games_in_pgn: $gameCount"
        "terminations: $terminationText"
        "faults: $faults"
        "node_budget: $($budget.Text)"
        "opening_sequence_sha256: $sequenceSha"
    )
    if ($budgetProblems.Count) {
        Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value ($auditLines + @(
            "status: failed"
            "runner_exit: 0"
            "pgn_sha256: $pgnSha"
            "finished_utc: $((Get-Date).ToUniversalTime().ToString('u'))"
        ))
        throw "Datagen node-budget audit failed: $($budgetProblems -join '; ')."
    }
    if ($gameCount -ne $expectedGames -or $faults -ne 0) {
        Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value ($auditLines + @(
            "status: failed"
            "runner_exit: 0"
            "pgn_sha256: $pgnSha"
            "finished_utc: $((Get-Date).ToUniversalTime().ToString('u'))"
        ))
        throw "Datagen audit failed: $gameCount of $expectedGames games, $faults faults ($terminationText)."
    }
    Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value ($auditLines + @(
        "status: complete"
        "runner_exit: 0"
        "games_total: $expectedGames"
        "pgn_bytes: $pgnBytes"
        "pgn_sha256: $pgnSha"
        "finished_utc: $((Get-Date).ToUniversalTime().ToString('u'))"
    ))

    Write-Host ""
    Write-Host "Done. PGN: $OutputPgn"
    Write-Host "Manifest: $manifestPath"

    # Print rough position estimate
    try {
        $lineCount = (Get-Content $OutputPgn -Encoding utf8 | Measure-Object -Line).Lines
        # Very rough: ~35-40 qualifying positions per game after filtering
        $estimatedPositions = [int]($games * 35)
        Write-Host ("Lines in PGN : {0:N0}" -f $lineCount)
        Write-Host ("Estimated qualifying positions after extract.py : ~{0:N0}" -f $estimatedPositions)
    } catch { }

} finally {
    Pop-Location
}
