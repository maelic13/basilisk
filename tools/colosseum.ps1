<#
.SYNOPSIS
    Run a guarded Basilisk match through the pinned Colosseum CLI.

.DESCRIPTION
    The committed TOML files own common conditions. This wrapper proves the
    host, runner, engine provenance, advertised options and resolved policy
    before play, writes a complete manifest, then checks the runner status and
    independently recounts the PGN.

    A two-arm run may give arm B its own thread count (-ThreadsB) or clock
    (-BaseMsB, -IncrementMsB): a self-relative scaling read plays an engine
    at four threads against itself at one, and its time-odds leg at twice the
    time against itself. A null pair and a gauntlet refuse both.

    -ExternalB lets a fixed match's arm B be a foreign engine with no
    Basilisk build manifest, such as the search oracle at its measured time
    odds (B.11.1, RAR-O08's conditions). Both arms are pinned by
    -ExpectSha256, arm A keeps every manifest check, -ExpectBench names arm
    B as -1, and arm equality (flavor, compiler) is not checked. An SPRT
    and a null pair refuse it. -ExpectBench -1,-1 makes arm A foreign too: one
    reference engine against itself, the same file on both arms, at the thread
    or clock odds of a self-relative control.

    Placement is automatic with a core of headroom. A run in which any side
    has more than one thread is sibling-free: the pinned runner gives such an
    engine one logical CPU of each of its physical cores and no SMT sibling,
    and the wrapper checks the resolved plan says so, because Windows packs a
    multi-thread engine onto the siblings of a slot that holds them (Rarog
    RAR-M82).

    -MovesPerPeriod N plays a cyclic control on both arms: -BaseMs every N
    moves, repeating, plus -IncrementMs, with unused time carried into the
    next period; the engines are sent movestogo.

    -Ponder plays with the UCI ponder protocol on both arms. Both engines then
    search at once, so each has its own cores (one physical core per thread).
    It needs base and increment clocks. A protocol failure is an engine fault,
    so the match's fault rules make it a hard gate.

    -Placement siblings is B.5.7's sibling-paired one-thread form: -Concurrency
    games, two per physical core, one on each SMT sibling, on the first
    Concurrency/2 game cores (never CPU 0's), the rest left free. It needs the
    prototype runner's --slot-per-logical-cpu, named by -CliPath and -PinPath;
    the pinned runner has no such option. A registered experiment only
    (BAS-S58).

    -ManifestNote adds its lines to the manifest before the first game: what a
    launcher fixed that no other line states, such as the hash of the vector an
    arm's options came from.
#>
param(
    [ValidateSet('sprt', 'match', 'calibrate', 'gauntlet')][string]$Mode = 'sprt',
    [ValidateSet('default', 'removal', 'repair', 'wide', 'notworse')][string]$Bracket = 'default',
    [string]$EngineA = '',
    [string]$EngineB = '',
    [string]$NameA = 'New',
    [string]$NameB = 'Base',
    [Parameter(Mandatory)][string]$Dir,
    [int]$MaxPairs = 0,
    [int]$Games = 0,
    [int]$Seed = 0,
    [string[]]$OptionsA = @(),
    [string[]]$OptionsB = @(),
    [int]$Hash = 64,
    [int]$Threads = 1,
    [int]$ThreadsB = 0,
    [int]$BaseMs = 3000,
    [int]$IncrementMs = 30,
    [int]$BaseMsB = -1,
    [int]$IncrementMsB = -1,
    [ValidateSet('', 'auto', 'siblings')][string]$Placement = '',
    [int]$MarginMs = 20,
    [int]$MovesPerPeriod = 0,
    [switch]$Ponder,
    [int]$Concurrency = 0,
    [string]$ExpectRevision = '',
    [long[]]$ExpectBench = @(),
    [string[]]$ExpectSha256 = @(),
    [string[]]$ThreadOptionNames = @(),
    [switch]$ExternalB,
    [switch]$AllowDirtyTree,
    [switch]$AllowBusyHost,
    [switch]$DryRun,
    [double]$MaxHostBusyPercent = 15,
    [double]$TimeLossRateCeiling = 0.5,
    [double]$OpponentFaultRatePercent = 1.0,
    [string[]]$ExtraArgs = @(),
    [string]$RunFile = '',
    [string[]]$ManifestNote = @(),
    [string]$Book = "$PSScriptRoot\books\UHO_Lichess_4852_v1.epd",
    [string]$CliPath = "$PSScriptRoot\bin\colosseum-cli.exe",
    [string]$PinPath = "$PSScriptRoot\colosseum\colosseum.pin.json",
    [string]$Python = ''
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\harness_common.ps1')
if (-not $Python) { $Python = Resolve-HarnessPython }

$splitOptions = {
    param($items)
    ,@($items | ForEach-Object { $_ -split ',' } |
        ForEach-Object { $_.Trim().Trim('"') } | Where-Object { $_ })
}
$OptionsA = & $splitOptions $OptionsA
$OptionsB = & $splitOptions $OptionsB

$twoArm = $Mode -in @('sprt', 'match', 'calibrate')
if ($twoArm -and (-not $EngineA -or -not $EngineB)) { throw "-Mode $Mode requires -EngineA and -EngineB." }
if ($Mode -eq 'sprt' -and $MaxPairs -le 0) { throw '-MaxPairs is required for an SPRT.' }
if ($Mode -ne 'sprt' -and $PSBoundParameters.ContainsKey('MaxPairs')) { throw "-Mode $Mode ignores -MaxPairs." }
if ($Mode -eq 'sprt' -and $PSBoundParameters.ContainsKey('Games')) { throw '-Mode sprt ignores -Games; use -MaxPairs.' }
if ($Mode -in @('match', 'calibrate') -and $Games -gt 0 -and ($Games -lt 2 -or ($Games % 2))) {
    throw '-Games must be a positive even number.'
}
if ($Mode -eq 'gauntlet' -and $ExtraArgs.Count -eq 0) { throw '-Mode gauntlet requires participants in -ExtraArgs.' }
if ($Mode -ne 'sprt' -and $PSBoundParameters.ContainsKey('Bracket')) { throw "-Mode $Mode ignores -Bracket." }
if ($Hash -lt 1 -or $Threads -lt 1) { throw '-Hash and -Threads must be positive.' }
# Arm B plays at its own thread count and clock only when they are given.
$threadsB = if ($PSBoundParameters.ContainsKey('ThreadsB')) { $ThreadsB } else { $Threads }
$baseMsB = if ($PSBoundParameters.ContainsKey('BaseMsB')) { $BaseMsB } else { $BaseMs }
$incrementMsB = if ($PSBoundParameters.ContainsKey('IncrementMsB')) { $IncrementMsB } else { $IncrementMs }
if ($threadsB -lt 1) { throw '-ThreadsB must be positive.' }
if ($baseMsB -lt 1 -or $incrementMsB -lt 0) { throw '-BaseMsB must be positive and -IncrementMsB not negative.' }
$threadOdds = $threadsB -ne $Threads
$clockOdds = $baseMsB -ne $BaseMs -or $incrementMsB -ne $IncrementMs
if (($threadOdds -or $clockOdds) -and $Mode -in @('calibrate', 'gauntlet')) {
    throw "-Mode $Mode refuses -ThreadsB, -BaseMsB and -IncrementMsB: " +
        $(if ($Mode -eq 'calibrate') { "a null pair's arms are identical." } else { 'a gauntlet has one thread count and one clock.' })
}
if ($ExternalB) {
    if ($Mode -ne 'match') { throw "-ExternalB is a fixed-match form; -Mode $Mode needs Basilisk builds on both arms." }
    if ($ExpectSha256.Count -ne 2 -or @($ExpectSha256 | Where-Object { $_ -notmatch '^[0-9a-fA-F]{64}$' }).Count) {
        throw '-ExternalB requires -ExpectSha256 with a well-formed SHA-256 for each arm.'
    }
    if ($ExpectBench.Count -ne 2 -or $ExpectBench[0] -lt -1 -or $ExpectBench[1] -ne -1) {
        throw '-ExternalB requires -ExpectBench <arm A bench>,-1: arm A is a Basilisk build, arm B has no fingerprint.'
    }
    if ($ExpectBench[0] -eq -1 -and $ExpectSha256[0] -ne $ExpectSha256[1]) {
        throw '-ExpectBench -1,-1 is one reference engine against itself; the arms name two different files.'
    }
}
$externalArms = @(($ExternalB -and $ExpectBench[0] -eq -1), [bool]$ExternalB)
$maxThreads = [Math]::Max($Threads, $threadsB)
if (-not $Placement) { $Placement = 'auto' }
if ($MovesPerPeriod -lt 0) { throw '-MovesPerPeriod must not be negative.' }
if ($MovesPerPeriod -gt 0) {
    if (-not $twoArm) { throw "-MovesPerPeriod is a two-arm form; -Mode $Mode refuses it." }
    if ($Ponder) { throw '-Ponder needs base and increment clocks; -MovesPerPeriod refuses it.' }
}
if ($Ponder) {
    if (-not $twoArm) { throw "-Ponder is a two-arm form; -Mode $Mode refuses it." }
    if ($Placement -eq 'siblings') { throw '-Ponder gives each engine its own cores; -Placement siblings refuses it.' }
}
if ($Placement -eq 'siblings') {
    if ($maxThreads -ne 1) { throw '-Placement siblings is a one-thread form; both sides play at Threads=1.' }
    if ($Mode -eq 'gauntlet') { throw '-Placement siblings is a two-arm form; a gauntlet refuses it.' }
    if ($Concurrency -le 0) { throw '-Placement siblings needs an explicit -Concurrency (the registered 28 or 30).' }
    if (-not $PSBoundParameters.ContainsKey('PinPath') -or -not $PSBoundParameters.ContainsKey('CliPath')) {
        throw '-Placement siblings needs the prototype runner: pass -CliPath and -PinPath; the pinned runner has no --slot-per-logical-cpu.'
    }
}

Write-Host ''
Write-Host 'Preflight:'
$hostState = Assert-HarnessHostIdle -MaxBusyPercent $MaxHostBusyPercent -Allow:$AllowBusyHost
$cli = Assert-ColosseumCli -Path $CliPath -PinPath $PinPath
Write-Host "  Runner pin OK: $($cli.Version), $($cli.Sha256.Substring(0, 8))..."

$defaults = @{
    sprt = Join-Path $PSScriptRoot "colosseum\sprt-$Bracket.toml"
    match = Join-Path $PSScriptRoot 'colosseum\match-fixed.toml'
    calibrate = Join-Path $PSScriptRoot 'colosseum\calibrate-null.toml'
    gauntlet = Join-Path $PSScriptRoot 'colosseum\gauntlet.toml'
}
# The bounds each bracket's name promises, in normalized Elo, whatever run file plays it.
$brackets = @{ default = @(0, 3); removal = @(-5, 0); repair = @(-5, 5); wide = @(0, 10); notworse = @(-10, 0) }
if (-not $RunFile) { $RunFile = $defaults[$Mode] }
if (-not (Test-Path -LiteralPath $RunFile -PathType Leaf)) { throw "Run file not found: $RunFile" }
$RunFile = (Resolve-Path -LiteralPath $RunFile).Path
if (-not (Test-Path -LiteralPath $Book -PathType Leaf)) { throw "Book not found: $Book" }
$Book = (Resolve-Path -LiteralPath $Book).Path

$engines = @()
if ($twoArm) {
    $engines = @(
        [pscustomobject]@{ Path = $EngineA; Label = $NameA; Options = $OptionsA }
        [pscustomobject]@{ Path = $EngineB; Label = $NameB; Options = $OptionsB }
    )
} else {
    $engineIndexes = for ($i = 0; $i -lt $ExtraArgs.Count; $i++) { if ($ExtraArgs[$i] -eq '--engine') { $i + 1 } }
    foreach ($index in $engineIndexes) {
        if ($index -ge $ExtraArgs.Count) { throw "--engine in -ExtraArgs has no path." }
        $engines += [pscustomobject]@{ Path = $ExtraArgs[$index]; Label = "participant$($engines.Count + 1)"; Options = @() }
    }
    if ($engines.Count -lt 2) { throw 'A gauntlet requires at least two --engine entries.' }
    $labels = @(for ($i = 0; $i -lt $ExtraArgs.Count; $i++) {
        if ($ExtraArgs[$i] -eq '--label' -and $i + 1 -lt $ExtraArgs.Count) { $ExtraArgs[$i + 1] }
    })
    if ($labels.Count -ne $engines.Count) {
        throw "A gauntlet requires one --label per engine; got $($labels.Count), expected $($engines.Count)."
    }
    for ($i = 0; $i -lt $engines.Count; $i++) { $engines[$i].Label = $labels[$i] }
    for ($i = 0; $i -lt $ExtraArgs.Count; $i++) {
        if ($ExtraArgs[$i] -ne '--engine-option') { continue }
        if ($i + 1 -ge $ExtraArgs.Count -or $ExtraArgs[$i + 1] -notmatch '^(?<index>[1-9][0-9]*):(?<option>.+)$') {
            throw '--engine-option must be followed by INDEX:NAME=VALUE.'
        }
        $participant = [int]$Matches.index
        if ($participant -gt $engines.Count) { throw "--engine-option index $participant exceeds the $($engines.Count)-engine field." }
        $engines[$participant - 1].Options = @($engines[$participant - 1].Options) + $Matches.option
    }
}
foreach ($arm in $engines) {
    if (-not (Test-Path -LiteralPath $arm.Path -PathType Leaf)) { throw "Engine not found: $($arm.Path)" }
    $arm.Path = (Resolve-Path -LiteralPath $arm.Path).Path
}
if ($ExpectBench.Count -ne $engines.Count) {
    throw "-ExpectBench is required once per engine; got $($ExpectBench.Count), expected $($engines.Count)."
}
if ($Mode -eq 'gauntlet') {
    if ($ExpectSha256.Count -ne $engines.Count) {
        throw "-ExpectSha256 is required once per gauntlet engine; got $($ExpectSha256.Count), expected $($engines.Count)."
    }
    if ($ThreadOptionNames.Count -ne $engines.Count) {
        throw "-ThreadOptionNames is required once per gauntlet engine; got $($ThreadOptionNames.Count), expected $($engines.Count)."
    }
}

$manifests = @{}
for ($i = 0; $i -lt $engines.Count; $i++) {
    $arm = $engines[$i]
    if ($Mode -eq 'gauntlet') {
        if ($ExpectSha256[$i] -notmatch '^[0-9a-fA-F]{64}$') { throw "Malformed registered SHA-256 for $($arm.Label)." }
        $actualSha = Get-HarnessSha256 $arm.Path
        if ($actualSha -ne $ExpectSha256[$i]) {
            throw "PROVENANCE MISMATCH - $($arm.Label) SHA-256 is $actualSha, not registered $($ExpectSha256[$i])."
        }
        if ($ExpectBench[$i] -ge 0) {
            $manifests[$arm.Label] = Assert-EngineProvenance -Path $arm.Path -Label $arm.Label `
                -AllowDirtyTree:$AllowDirtyTree -ExpectRevision $ExpectRevision -ExpectBench $ExpectBench[$i]
        } else {
            $manifests[$arm.Label] = $null
        }
    } else {
        if ($ExternalB) {
            $actualSha = Get-HarnessSha256 $arm.Path
            if ($actualSha -ne $ExpectSha256[$i]) {
                throw "PROVENANCE MISMATCH - $($arm.Label) SHA-256 is $actualSha, not registered $($ExpectSha256[$i])."
            }
        }
        $manifests[$arm.Label] = if ($externalArms[$i]) { $null } else {
            Assert-EngineProvenance -Path $arm.Path -Label $arm.Label `
                -AllowDirtyTree:$AllowDirtyTree -ExpectRevision $ExpectRevision -ExpectBench $ExpectBench[$i]
        }
    }
    $details = @(Get-EngineUciOptions -Path $arm.Path -Detailed)
    $threadOption = if ($Mode -eq 'gauntlet') { $ThreadOptionNames[$i] } else { 'Threads' }
    $armThreads = if ($twoArm -and $i -eq 1) { $threadsB } else { $Threads }
    Assert-AdvertisedOptions -Advertised $details -Wanted @("Hash=$Hash", "${threadOption}=$armThreads") -Label $arm.Label
    if ($Ponder) { Assert-AdvertisedOptions -Advertised $details -Wanted @('Ponder=true') -Label $arm.Label }
    Assert-AdvertisedOptions -Advertised $details -Wanted $arm.Options -Label $arm.Label
}
if ($twoArm) {
    if ($ExternalB) {
        Write-Host "  $(if ($externalArms[0]) { 'Both arms are' } else { "Arm $NameB is" }) external, pinned by SHA-256; arm equality is not checked."
    } else {
        Assert-EngineArmEquality -ManifestA $manifests[$NameA] -ManifestB $manifests[$NameB] -LabelA $NameA -LabelB $NameB
    }
    $shaA = Get-HarnessSha256 $engines[0].Path
    $shaB = Get-HarnessSha256 $engines[1].Path
    if ($Mode -eq 'calibrate' -and $shaA -ne $shaB) { throw 'A null pair requires byte-identical binaries.' }
    if ($Mode -ne 'calibrate' -and $shaA -eq $shaB -and (($OptionsA -join '|') -eq ($OptionsB -join '|')) -and
        -not $threadOdds -and -not $clockOdds) {
        throw 'Identical binaries, options, threads and clock require -Mode calibrate.'
    }
}
Write-Host "  Engine manifests, fingerprints, compilers, flavors and UCI options verified."

if (-not [System.IO.Path]::IsPathRooted($Dir)) {
    $Dir = Join-Path (Get-Location).Path $Dir
}
$Dir = [System.IO.Path]::GetFullPath($Dir)
$storedConfig = Join-Path $Dir 'resolved-config.json'
if (Test-Path -LiteralPath $storedConfig) {
    $storedSeed = [int](Get-Content -LiteralPath $storedConfig -Raw | ConvertFrom-Json).master_seed
    if ($Seed -eq 0) { $Seed = $storedSeed; Write-Host "  Resuming at recorded seed $Seed." }
    elseif ($Seed -ne $storedSeed) { throw "$Dir records seed $storedSeed; -Seed $Seed would change a resumed run." }
}
$Seed = New-HarnessSeed -Requested $Seed
$siblingCpus = @()
if ($Placement -eq 'siblings') {
    $siblingCpus = @(Get-HarnessSiblingPairCpuList -Concurrency $Concurrency)
    $expectedConcurrency = $Concurrency
} else {
    # A ponder game's two engines search at once, so it holds both engines' cores.
    $coresPerGame = if ($Ponder) { 2 * $maxThreads } else { $maxThreads }
    $concurrencyInfo = Resolve-HarnessConcurrency -Requested $Concurrency -ReservePhysicalCores 1 -ThreadsPerGame $coresPerGame
    $expectedConcurrency = $concurrencyInfo.Concurrency
}

$commandArgs = @('--run-file', $RunFile)
if ($Mode -eq 'gauntlet') { $commandArgs += @('tournament', 'run') }
switch ($Mode) {
    'sprt' { $commandArgs += @($engines[0].Path, $engines[1].Path, '--max-pairs', "$MaxPairs") }
    'match' { $commandArgs += @($engines[0].Path, $engines[1].Path); if ($Games) { $commandArgs += @('--games', "$Games") } }
    'calibrate' { $commandArgs += @($engines[0].Path, $engines[1].Path); if ($Games) { $commandArgs += @('--games', "$Games") } }
}
function Get-SideOptions([string[]]$Own, [int]$SideThreads) {
    $names = @($Own | ForEach-Object { ($_ -split '=', 2)[0].Trim().ToLowerInvariant() })
    @(@("Hash=$Hash", "Threads=$SideThreads") | Where-Object { $names -notcontains ($_ -split '=', 2)[0].ToLowerInvariant() }) + @($Own)
}
if ($twoArm) {
    foreach ($option in (Get-SideOptions $OptionsA $Threads)) { $commandArgs += @('--a-option', $option) }
    foreach ($option in (Get-SideOptions $OptionsB $threadsB)) { $commandArgs += @('--b-option', $option) }
    if ($MovesPerPeriod -gt 0) {
        $commandArgs += @('--a-moves-per-period', "$MovesPerPeriod", '--a-base-ms', "$BaseMs", '--a-increment-ms', "$IncrementMs",
            '--b-moves-per-period', "$MovesPerPeriod", '--b-base-ms', "$baseMsB", '--b-increment-ms', "$incrementMsB")
    } elseif ($clockOdds) {
        $commandArgs += @('--b-base-ms', "$baseMsB", '--b-increment-ms', "$incrementMsB")
    }
    if ($Ponder) { $commandArgs += '--ponder' }
} else {
    $commandArgs += @('--option', "Hash=$Hash")
    for ($i = 0; $i -lt $engines.Count; $i++) {
        $commandArgs += @('--engine-option', "$($i + 1):$($ThreadOptionNames[$i])=$Threads")
    }
    $commandArgs += $ExtraArgs
}
$commandArgs += @('--concurrency', "$expectedConcurrency")
if ($Placement -eq 'siblings') {
    $commandArgs += @('--slot-per-logical-cpu', '--placement', ($siblingCpus -join ','))
} elseif ($Ponder) {
    $commandArgs += @('--cores-per-engine', "$maxThreads")
} else {
    $commandArgs += @('--cores-per-game', "$maxThreads")
}
$commandArgs += @('--seed', "$Seed", '--dir', $Dir)
# The run files name the UHO book; only a launcher that names another passes it.
if ($PSBoundParameters.ContainsKey('Book')) { $commandArgs += @('--book', $Book) }

$resultsDir = Join-Path $PSScriptRoot 'results'
New-Item -ItemType Directory -Force -Path $resultsDir | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$label = Split-Path $Dir -Leaf
$dryPath = Join-Path $resultsDir "colosseum_${Mode}_${label}_${stamp}.dry-run.json"
$notesPath = [IO.Path]::ChangeExtension($dryPath, '.notes.txt')
$manifestPath = Join-Path $resultsDir "colosseum_${Mode}_${label}_${stamp}.manifest.txt"
$logPath = Join-Path $resultsDir "colosseum_${Mode}_${label}_${stamp}.log"

& $cli.Path @commandArgs --dry-run --json 2> $notesPath > $dryPath
if ($LASTEXITCODE -ne 0) { throw "colosseum-cli refused the dry run (exit $LASTEXITCODE)." }
$dry = Get-Content -LiteralPath $dryPath -Raw | ConvertFrom-Json
$resolved = $dry.resolved_configuration
# An existing run directory whose stored configuration differs is refused by
# the runner; say so before anything is played or the directory is touched.
if ($dry.run_directory -and "$($dry.run_directory.outcome)" -eq 'refused') {
    throw "Colosseum would refuse $Dir`: $($dry.run_directory.reason)"
}
$violations = [System.Collections.Generic.List[string]]::new()
function Add-Violation([string]$Text) { $violations.Add($Text) }
$expectedCommand = if ($Mode -eq 'gauntlet') { 'tournament' } else { $Mode }
if ($dry.command -ne $expectedCommand) { Add-Violation "command '$($dry.command)', expected '$expectedCommand'" }
foreach ($rule in @('draw', 'resign', 'max_moves')) {
    if ($null -ne $resolved.adjudication.$rule) { Add-Violation "adjudication.$rule is set; games must terminate naturally" }
}
$controls = @()
foreach ($field in @('engine_a_time_control', 'engine_b_time_control', 'time_control')) {
    if ($resolved.PSObject.Properties.Name -contains $field) { $controls += ,@($field, $resolved.$field) }
}
if ($controls.Count -eq 0) { Add-Violation 'resolved configuration has no time control' }
foreach ($pair in $controls) {
    $name = $pair[0]; $control = $pair[1]
    $expectedBase = if ($name -eq 'engine_b_time_control') { $baseMsB } else { $BaseMs }
    $expectedIncrement = if ($name -eq 'engine_b_time_control') { $incrementMsB } else { $IncrementMs }
    if ($MovesPerPeriod -gt 0) {
        $period = $control.control.MovesPerPeriod
        if (-not $period) { Add-Violation "$name is not a moves-per-period control" }
        elseif ([int]$period.moves -ne $MovesPerPeriod -or [int]$period.period_ms -ne $expectedBase -or [int]$period.inc_ms -ne $expectedIncrement) {
            Add-Violation "$name is not $MovesPerPeriod moves in $expectedBase ms plus $expectedIncrement ms"
        }
    } else {
        if ([int]$control.control.Increment.base_ms -ne $expectedBase) { Add-Violation "$name base is not $expectedBase ms" }
        if ([int]$control.control.Increment.inc_ms -ne $expectedIncrement) { Add-Violation "$name increment is not $expectedIncrement ms" }
    }
    if ([int]$control.margin_ms -ne $MarginMs) { Add-Violation "$name margin is not $MarginMs ms" }
}
if ($Ponder -and -not $resolved.ponder) { Add-Violation 'pondering is not enabled in the resolved configuration' }
if (-not $Ponder -and $resolved.ponder) { Add-Violation 'pondering is enabled, but -Ponder was not given' }
if ($clockOdds -and @($controls | Where-Object { $_[0] -eq 'engine_b_time_control' }).Count -ne 1) {
    Add-Violation 'arm B has its own clock, but the resolved configuration states no engine_b_time_control'
}
foreach ($field in @('engine_a', 'engine_b')) {
    if ($resolved.PSObject.Properties.Name -contains $field) {
        $expectedThreads = if ($field -eq 'engine_b') { $threadsB } else { $Threads }
        if ([int]$resolved.$field.options.Hash.value -ne $Hash) { Add-Violation "$field Hash is not $Hash" }
        if ([int]$resolved.$field.options.Threads.value -ne $expectedThreads) { Add-Violation "$field Threads is not $expectedThreads" }
    }
}
if ($Mode -eq 'gauntlet') {
    $participants = @($resolved.plan.participants)
    if ($participants.Count -ne $engines.Count) { Add-Violation "gauntlet resolved $($participants.Count) participants, expected $($engines.Count)" }
    $design = $resolved.plan.design
    $gauntletDesign = $design.format.Gauntlet
    if (-not $gauntletDesign) { Add-Violation 'tournament format is not gauntlet' }
    $seeds = [int]$gauntletDesign.seeds
    $cycles = [int]$gauntletDesign.cycles
    $gamesPerPair = [int]$design.games_per_pair
    if ($seeds -ne 1) { Add-Violation "gauntlet has $seeds seeds, expected 1" }
    if ($gamesPerPair -ne 2) { Add-Violation "gauntlet games_per_pair is $gamesPerPair, expected 2 for paired openings" }
    $expectedGames = $seeds * ($participants.Count - $seeds) * $cycles * $gamesPerPair
    if (@($resolved.plan.schedule).Count -ne $expectedGames) {
        Add-Violation "gauntlet schedule has $(@($resolved.plan.schedule).Count) games, expected $expectedGames"
    }
    $expectedOpenings = $seeds * ($participants.Count - $seeds) * $cycles
    if ([int]$resolved.openings.scheduled_openings -ne $expectedOpenings) {
        Add-Violation "gauntlet schedules $($resolved.openings.scheduled_openings) openings, expected $expectedOpenings paired openings"
    }
    # Basilisk builds carry a manifest (ExpectBench >= 0); a foreign opponent is
    # pinned by hash alone. Only foreign games earn the runner a fault cap.
    $foreignGames = @{}
    for ($i = $seeds; $i -lt $engines.Count; $i++) {
        if ($ExpectBench[$i] -lt 0) { $foreignGames[$engines[$i].Label] = $seeds * $cycles * $gamesPerPair }
    }
    $basiliskLabels = @(for ($i = 0; $i -lt $engines.Count; $i++) { if ($ExpectBench[$i] -ge 0) { $engines[$i].Label } })
    $faultAllowance = Get-GauntletFaultAllowance -ForeignGames (($foreignGames.Values | Measure-Object -Sum).Sum) `
        -RatePercent $OpponentFaultRatePercent
    if ([int]$resolved.max_engine_faults -ne $faultAllowance) {
        Add-Violation "gauntlet permits $($resolved.max_engine_faults) engine faults, expected $faultAllowance ($OpponentFaultRatePercent% of foreign games)"
    }
    $fixed = @($resolved.fixed_ratings)
    if ($fixed.Count -ne $participants.Count - $seeds) {
        Add-Violation "gauntlet fixes $($fixed.Count) opponent ratings, expected $($participants.Count - $seeds)"
    }
    for ($i = $seeds; $i -lt $participants.Count; $i++) {
        $id = "$($participants[$i].participant.id)"
        $rating = [double]$participants[$i].initial_rating
        $frozen = @($fixed | Where-Object { "$($_.participant)" -eq $id })
        if ($frozen.Count -ne 1 -or [double]$frozen[0].rating -ne $rating) {
            Add-Violation "participant '$($engines[$i].Label)' is not fixed at its initial rating $rating"
        }
    }
    for ($i = 0; $i -lt [Math]::Min($participants.Count, $engines.Count); $i++) {
        $launch = $participants[$i].participant.launch
        $hashProperty = $launch.options.PSObject.Properties | Where-Object Name -EQ 'Hash' | Select-Object -First 1
        if (-not $hashProperty -or [int]$hashProperty.Value.value -ne $Hash) {
            Add-Violation "participant '$($engines[$i].Label)' Hash is not $Hash"
        }
        $threadName = $ThreadOptionNames[$i]
        $threadProperty = $launch.options.PSObject.Properties | Where-Object Name -EQ $threadName | Select-Object -First 1
        if (-not $threadProperty -or [int]$threadProperty.Value.value -ne $Threads) {
            Add-Violation "participant '$($engines[$i].Label)' $threadName is not $Threads"
        }
    }
}
if ($resolved.openings.path -ne $Book) { Add-Violation "book is '$($resolved.openings.path)', expected '$Book'" }
if ("$($resolved.openings.order)" -ne 'Random') { Add-Violation "opening order is '$($resolved.openings.order)', expected Random" }
if ($resolved.openings.wrap) { Add-Violation 'openings wrap; a run must not replay its book' }
try {
    Assert-HarnessResolvedPlacement -Resolved $resolved `
        -ExpectedConcurrency $expectedConcurrency -ThreadsPerGame $maxThreads -Placement $Placement `
        -ExpectedCpus $siblingCpus -Ponder:$Ponder
} catch {
    Add-Violation $_.Exception.Message
}
# Every run keeps each slot's engine processes between games. A command's
# default has changed between runner versions, so the resolved value is read.
$processes = $resolved.PSObject.Properties['engine_processes']
if (-not $processes -or "$($processes.Value)" -ne 'per-slot') {
    Add-Violation "engine processes are '$(if ($processes) { $processes.Value } else { 'unstated' })', expected per-slot"
}
if ([int]$resolved.master_seed -ne $Seed) { Add-Violation "seed is $($resolved.master_seed), expected $Seed" }
if ($Mode -eq 'sprt') {
    if ("$($resolved.design.parameters.model)" -ne 'normalized') { Add-Violation 'SPRT model is not normalized' }
    if ([int]$resolved.design.max_pairs -ne $MaxPairs) { Add-Violation "cap is $($resolved.design.max_pairs), expected $MaxPairs" }
    $wanted = [ordered]@{ elo0 = $brackets[$Bracket][0]; elo1 = $brackets[$Bracket][1]; alpha = 0.05; beta = 0.05 }
    foreach ($bound in $wanted.Keys) {
        $value = $resolved.design.parameters.$bound
        if ($null -eq $value -or [Math]::Abs([double]$value - $wanted[$bound]) -gt 1e-9) {
            Add-Violation "SPRT $bound is '$value', expected $($wanted[$bound]) for the bracket '$Bracket'"
        }
    }
}
if ($violations.Count) {
    foreach ($violation in $violations) { Write-Host "  POLICY: $violation" -ForegroundColor Red }
    throw "Resolved configuration is not Basilisk policy ($($violations.Count) violation(s): $($violations -join '; ')); see $dryPath."
}
Write-Host '  Resolved configuration matches Basilisk policy.'

$repoSha = (git rev-parse HEAD).Trim()
$repoDirty = [bool](git status --porcelain)
$lines = [System.Collections.Generic.List[string]]::new()
$lines.Add("mode:             $Mode")
$lines.Add("run_file:         $RunFile")
$lines.Add("run_file_sha256:  $(Get-HarnessSha256 $RunFile)")
$lines.Add("run_directory:    $Dir")
if ($Mode -eq 'sprt') {
    $lines.Add("sprt:             $Bracket [$($brackets[$Bracket] -join ', ')] nElo, alpha 0.05, beta 0.05, cap $MaxPairs pairs")
}
for ($i = 0; $i -lt $engines.Count; $i++) {
    $arm = $engines[$i]; $manifest = $manifests[$arm.Label]
    $lines.Add("engine_$($arm.Label): $($arm.Path)")
    $lines.Add("  sha256:         $(Get-HarnessSha256 $arm.Path)")
    $lines.Add("  revision:       $(if ($manifest) { $manifest.GitSha } else { 'external binary; SHA-256 frozen' })")
    $lines.Add("  flavor:         $(if ($manifest) { $manifest.Flavor } else { 'external' })")
    $lines.Add("  umbrella:       $(if ($manifest) { "$($manifest.ArmOption)=$($manifest.ArmState)" } else { 'n/a' })")
    $lines.Add("  compiler:       $(if ($manifest) { $manifest.Compiler } else { 'unknown' })")
    $lines.Add("  bench:          $(if ($manifest) { $manifest.Bench } else { 'not applicable' })")
    if ($Mode -eq 'gauntlet') { $lines.Add("  thread_option:  $($ThreadOptionNames[$i])=$Threads") }
}
$lines.Add("expect_revision:  $(if ($ExpectRevision) { $ExpectRevision } else { '(manifest only)' })")
$lines.Add("expect_bench:     $($ExpectBench -join ', ')")
$lines.Add("repo_revision:    $repoSha")
$lines.Add("repo_dirty:       $repoDirty")
$lines.Add("runner:           $($cli.Path)")
$lines.Add("runner_version:   $($cli.Version)")
$lines.Add("runner_sha256:    $($cli.Sha256)")
$lines.Add("runner_revision:  $($cli.Pin.revision)")
$lines.Add("book:             $Book")
$lines.Add("book_sha256:      $(Get-HarnessSha256 $Book)")
$lines.Add("opening_seed:     $Seed")
$lines.Add("adjudication:     none (natural termination)")
$lines.Add("hash_mb:          $Hash")
$lines.Add("threads:          $(if ($threadOdds) { "A $Threads, B $threadsB" } else { $Threads })")
$periodText = if ($MovesPerPeriod -gt 0) { "$MovesPerPeriod moves in " } else { '' }
$lines.Add("time_control:     $(if ($clockOdds) { "A $periodText${BaseMs}+${IncrementMs} ms, B $periodText${baseMsB}+${incrementMsB} ms" } else { "$periodText${BaseMs}+${IncrementMs} ms" }); margin $MarginMs ms")
$lines.Add("ponder:           $([bool]$Ponder)")
$lines.Add("cores_per_game:   $(if ($Placement -eq 'siblings') { 'one logical CPU (shared-logical-cpu)' } elseif ($Ponder) { "$($resolved.execution.allocation.cores_per_engine) per engine" } else { $resolved.execution.allocation.cores_per_game })")
$siblingRule = if ($resolved.execution.placement_policy.siblings) { ", $($resolved.execution.placement_policy.siblings)" } else { '' }
$placementText = switch ($Placement) {
    'siblings' { "siblings, explicit ($($siblingCpus -join ',')), one game per logical CPU, two per physical core" }
    default { "auto, headroom $($resolved.execution.placement_policy.headroom_physical_cores) physical core(s)$siblingRule" }
}
$lines.Add("placement:        $placementText")
$lines.Add("concurrency:      $($resolved.execution.concurrency)")
$lines.Add("host_busy_percent: $($hostState.BusyPercent)")
$lines.Add("host_idle_waived: $($hostState.Waived)")
$lines.Add("dry_run_json:     $dryPath")
$lines.Add("dry_run_sha256:   $(Get-HarnessSha256 $dryPath)")
$lines.Add("command:          $($cli.Path) $($commandArgs -join ' ')")
foreach ($note in $ManifestNote) { $lines.Add($note) }
$lines.Add("started_utc:      $((Get-Date).ToUniversalTime().ToString('u'))")
$lines | Set-Content -LiteralPath $manifestPath -Encoding utf8

if ($DryRun) {
    Add-Content -LiteralPath $manifestPath -Value 'dry_run_only:     true' -Encoding utf8
    Write-Host "Dry run accepted. Manifest: $manifestPath"
    return
}

$returned = $false
$process = $null
$run = @{}
try {
    # The runner's progress is passed through live; the log keeps both streams.
    $streamed = Invoke-ColosseumStreamed -Path $cli.Path -Arguments $commandArgs -State $run
    $process = $streamed.Process
    $runExit = $streamed.ExitCode
    @($streamed.Stdout, $streamed.Stderr) | Where-Object { $_ } | Set-Content -LiteralPath $logPath -Encoding utf8
    $returned = $true
} finally {
    if (-not $process) { $process = $run.Process }
    if (-not $returned) {
        if ($process -and -not $process.HasExited) { $process.Kill($true) }
        Add-Content -LiteralPath $manifestPath -Value 'interrupted:      wrapper stopped before a runner verdict'
    }
    if ($process) { $process.Dispose() }
}
$exit = Resolve-ColosseumExit -Mode $Mode -ExitCode $runExit
if ($exit.Kind -ne 'outcome') { throw "colosseum-cli exited $runExit ($($exit.Kind)); see $Dir." }

$recordPath = Join-Path $Dir 'run-record.json'
if (-not (Test-Path -LiteralPath $recordPath)) { throw "No run-record.json in $Dir." }
$record = Get-Content -LiteralPath $recordPath -Raw | ConvertFrom-Json
$scored = [int]$record.official_sample.scored_games
if ($Mode -eq 'gauntlet') {
    $resultPath = Join-Path $Dir 'result.json'
    if (-not (Test-Path -LiteralPath $resultPath)) { throw "No result.json in $Dir." }
    $result = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
    if ("$($result.status)" -ne 'completed') { throw "Tournament status is '$($result.status)', not completed; see $Dir." }
    $statsJson = & $cli.Path stats --json $Dir 2> $null
    if ($LASTEXITCODE -ne 0) { throw "colosseum-cli stats could not read $Dir (exit $LASTEXITCODE)." }
    $stats = ($statsJson -join "`n") | ConvertFrom-Json
    $opponentFaults = @(Assert-ColosseumGauntletFaults -Faults $stats.report.faults -BasiliskLabels $basiliskLabels `
        -ForeignGames $foreignGames -RatePercent $OpponentFaultRatePercent `
        -ResultEngineFaults ([int]$result.engine_faults) -ResultInfrastructureFaults ([int]$result.infrastructure_faults) -Dir $Dir)
    if ([int]$result.results.games_scheduled -ne $expectedGames -or
        [int]$result.results.games_scored -ne $expectedGames -or
        @($result.games).Count -ne $expectedGames -or $scored -ne $expectedGames) {
        throw "Tournament did not produce the registered $expectedGames-game sample; see $Dir."
    }
    $censusPath = Join-Path $Dir 'pgn-census.json'
    $censusArgs = @(
        (Join-Path $PSScriptRoot 'diag\pgn_census.py'), '--pgn', (Join-Path $Dir 'games.pgn'),
        '--engine', $engines[0].Label, '--opponents'
    ) + @($engines | Select-Object -Skip 1 | ForEach-Object { $_.Label }) + @('--json', $censusPath)
    $censusOutput = & $Python @censusArgs 2>&1
    $censusExit = $LASTEXITCODE
    if ($censusExit -ne 0) { throw "Independent tournament PGN census failed: $($censusOutput -join ' ')" }
    $census = Get-Content -LiteralPath $censusPath -Raw | ConvertFrom-Json
    if ([int]$census.games_in_pgn -ne $expectedGames -or [int]$census.engine_games -ne $expectedGames) {
        throw "Tournament PGN census found $($census.engine_games) of $($census.games_in_pgn) registered games, expected $expectedGames."
    }
    $expectedPairGames = $cycles * $gamesPerPair
    foreach ($opponent in @($engines | Select-Object -Skip 1)) {
        $row = $census.records.PSObject.Properties | Where-Object Name -EQ $opponent.Label | Select-Object -First 1
        if (-not $row -or [int]$row.Value.games -ne $expectedPairGames -or
            [int]$row.Value.white_games -ne $expectedPairGames / 2 -or
            [int]$row.Value.black_games -ne $expectedPairGames / 2 -or
            [int]$row.Value.unfinished -ne 0) {
            throw "Tournament PGN census does not contain a balanced, finished $expectedPairGames-game row for $($opponent.Label)."
        }
    }
    Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value @(
        "completed_utc:    $((Get-Date).ToUniversalTime().ToString('u'))"
        "exit_code:        $runExit ($($exit.Verdict))"
        "scored_games:     $scored (independent PGN census agrees)"
        "run_record_sha256: $(Get-HarnessSha256 $recordPath)"
        "result_sha256:    $(Get-HarnessSha256 $resultPath)"
        "pgn_sha256:       $(Get-HarnessSha256 (Join-Path $Dir 'games.pgn'))"
        "pgn_census_sha256: $(Get-HarnessSha256 $censusPath)"
        "opponent_faults:  $(if ($opponentFaults.Count) { $opponentFaults -join '; ' } else { 'none' })"
    )
    $faultText = if ($opponentFaults.Count) { "no Basilisk fault; opponent faults within the rule: $($opponentFaults -join '; ')" } else { 'zero faults' }
    Write-Host "Tournament finished: $scored games, $faultText; PGN census agrees."
    Write-Host "Manifest: $manifestPath"
    return
}
$status = Get-ColosseumRunStatus -CliPath $cli.Path -Dir $Dir
if ($status.durable.journal.refused) { throw "Runner journal/checkpoint mismatch: $($status.durable.journal.refused)." }
Assert-ColosseumRunFaults -Status $status -ScoredGames $scored -TimeLossRateCeiling $TimeLossRateCeiling -Dir $Dir | Out-Null

$recountJson = & $Python (Join-Path $PSScriptRoot 'diag\colosseum_recount.py') --json $Dir 2>&1
$recountExit = $LASTEXITCODE
$recount = @(($recountJson -join "`n") | ConvertFrom-Json)[0]
if ($recountExit -ne 0 -or -not $recount.comparable -or -not $recount.agrees) {
    throw "Independent PGN recount did not agree with the runner; see $Dir."
}
Add-Content -LiteralPath $manifestPath -Encoding utf8 -Value @(
    "completed_utc:    $((Get-Date).ToUniversalTime().ToString('u'))"
    "exit_code:        $runExit ($($exit.Verdict))"
    "scored_games:     $scored"
    "pentanomial:      $($recount.pentanomial -join ', ') (independent PGN recount agrees)"
    "run_record_sha256: $(Get-HarnessSha256 $recordPath)"
    "pgn_sha256:       $(Get-HarnessSha256 (Join-Path $Dir 'games.pgn'))"
)
Write-Host "Run finished: $($exit.Verdict), $scored games, zero disallowed faults; PGN recount agrees."
Write-Host "Manifest: $manifestPath"
