[CmdletBinding()]
param(
    [string]$Tag = 'v0.1.3',
    [string]$RepoUrl = 'https://github.com/mrodgersjs-web/james-job-launch-toolkit.git',
    [string]$ASIDE_SKILLS_DIR = $env:ASIDE_SKILLS_DIR,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
# Keep native exit handling identical in Windows PowerShell 5.1 and PowerShell 7.
$PSNativeCommandUseErrorActionPreference = $false
$phase = 'PREFLIGHT'

function Assert-NoLinks([string]$Path) {
    $item = Get-Item -LiteralPath $Path -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point is not allowed: $Path" }
    if ($item.PSIsContainer) {
        foreach ($child in Get-ChildItem -LiteralPath $Path -Force) {
            Assert-NoLinks $child.FullName
        }
    }
}

try {
    if (-not $Tag -or -not $RepoUrl) { throw 'Tag and RepoUrl must not be empty.' }
    if (-not $env:USERPROFILE) { throw 'USERPROFILE is not set.' }
    $sourceRoot = Split-Path -Parent $PSScriptRoot
    $target = Join-Path $env:USERPROFILE 'Developer/james-job-launch'

    if (-not $DryRun) {
        $phase = 'MISSING_GIT'
        $git = Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $git) { throw 'Install git and add it to PATH.' }
        $phase = 'MISSING_PYTHON'
        $pythonFound = $false
        foreach ($name in @('python', 'python3', 'py')) {
            $python = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
            if (-not $python) { continue }
            $pythonArgs = @('-c', 'import sys; sys.exit(not ((3, 11) <= sys.version_info < (4,)))')
            if ($name -eq 'py') { $pythonArgs = @('-3') + $pythonArgs }
            try {
                & $python.Source @pythonArgs 2>$null
                if ($LASTEXITCODE -eq 0) { $pythonFound = $true; break }
            } catch { continue }
        }
        if (-not $pythonFound) { throw 'Add Python 3.11 or newer (Python 3) to PATH.' }
        $phase = 'MISSING_UV'
        $uv = Get-Command uv -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $uv) {
            $pinFile = Join-Path $sourceRoot 'packs/blueprints/james-job-launch/pins.json'
            $pins = Get-Content -Raw -LiteralPath $pinFile | ConvertFrom-Json
            if (-not $pins.uv_windows_install_command) { throw 'Pinned command missing from pins.json.' }
            Write-Output "Pinned install command: $($pins.uv_windows_install_command)"
            throw 'Install uv and add it to PATH, then rerun.'
        }
    }

    $phase = 'ASIDE_ACCOUNT'
    $skillsDir = $ASIDE_SKILLS_DIR
    $asideUsers = Join-Path $env:USERPROFILE '.aside/u'
    $matchesForJames = @()
    $accountSkills = @()
    if (Test-Path -LiteralPath $asideUsers -PathType Container) {
        foreach ($account in Get-ChildItem -LiteralPath $asideUsers -Directory -Force) {
            $candidate = Join-Path $account.FullName 'skills'
            $settings = Join-Path $account.FullName 'settings.json'
            if (-not (Test-Path -LiteralPath $candidate -PathType Container)) { continue }
            $accountSkills += $candidate
            if ((Test-Path -LiteralPath $settings -PathType Leaf) -and
                (Select-String -LiteralPath $settings -SimpleMatch 'jloehr2131@gmail.com' -Quiet)) {
                $matchesForJames += $candidate
            }
        }
    }
    if ($matchesForJames.Count -gt 1) { throw 'AMBIGUOUS_ASIDE_ACCOUNT: more than one settings.json matches James.' }
    if ($matchesForJames.Count -eq 1) { $skillsDir = $matchesForJames[0] }
    elseif (-not $skillsDir) {
        if ($accountSkills.Count -eq 1) { $skillsDir = $accountSkills[0] }
        else { throw 'James, pass -ASIDE_SKILLS_DIR with your Aside skills folder (the one holding your own skills).' }
    }
    $skillsDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($skillsDir)
    if (Test-Path -LiteralPath (Join-Path $skillsDir 'user') -PathType Container) { $skillsDir = Join-Path $skillsDir 'user' }

    if ($DryRun) {
        Write-Output 'DRY RUN: no changes'
        Write-Output 'Check git, Python 3.11+ and uv on PATH.'
        if (Test-Path -LiteralPath $target) {
            Write-Output "Fetch tags from origin in $target and check out $Tag."
        } else {
            Write-Output "Clone $RepoUrl into $target and check out $Tag."
        }
        Write-Output 'Run uv lock, then uv sync --frozen.'
        Write-Output "Copy skills/* into $skillsDir and record it as ASIDE_SKILLS_DIR in .env."
        Write-Output 'Create .env if absent, run doctor check --json, and print skills/james-launch/ROUTINE.md.'
        exit 0
    }

    if (Test-Path -LiteralPath $target) {
        $phase = 'NOT_A_GIT_CHECKOUT'
        $targetItem = Get-Item -LiteralPath $target -Force
        if ($targetItem.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Use the actual checkout: $target" }
        $checkout = & $git.Source -C $target rev-parse --show-toplevel
        if ($LASTEXITCODE -ne 0 -or [IO.Path]::GetFullPath($checkout) -ne [IO.Path]::GetFullPath($target)) { throw $target }
        $phase = 'GIT_FETCH_FAILED'
        & $git.Source -C $target fetch --tags origin
        if ($LASTEXITCODE -ne 0) { throw "git exit $LASTEXITCODE" }
    } else {
        $phase = 'GIT_CLONE_FAILED'
        & $git.Source clone --no-checkout -- $RepoUrl $target
        if ($LASTEXITCODE -ne 0) { throw "git exit $LASTEXITCODE" }
    }
    $phase = 'GIT_CHECKOUT_FAILED'
    & $git.Source -C $target checkout --detach "refs/tags/$Tag"
    if ($LASTEXITCODE -ne 0) { throw "Tag $Tag, git exit $LASTEXITCODE" }

    Push-Location -LiteralPath $target
    try {
        # uv.lock is tracked: sync it as-is; run uv lock only when the lock file is absent.
        if (-not (Test-Path -LiteralPath 'uv.lock')) {
            $phase = 'UV_LOCK_FAILED'
            & $uv.Source lock
            if ($LASTEXITCODE -ne 0) { throw "uv exit $LASTEXITCODE" }
        }
        $phase = 'UV_SYNC_FAILED'
        & $uv.Source sync --frozen
        if ($LASTEXITCODE -ne 0) { throw "uv exit $LASTEXITCODE" }

        $phase = 'SKILL_COPY_FAILED'
        if (-not (Test-Path -LiteralPath $skillsDir)) {
            New-Item -ItemType Directory -Path $skillsDir -Force | Out-Null
        }
        $skillsTarget = Get-Item -LiteralPath $skillsDir -Force
        if (-not $skillsTarget.PSIsContainer -or ($skillsTarget.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw 'Use the actual Aside skills directory, not a link.'
        }
        foreach ($skill in Get-ChildItem -LiteralPath 'skills' -Directory -Force) {
            Assert-NoLinks $skill.FullName
            $destination = Join-Path $skillsDir $skill.Name
            if (Test-Path -LiteralPath $destination) {
                if (-not (Test-Path -LiteralPath $destination -PathType Container)) { throw "Not a directory: $destination" }
                Assert-NoLinks $destination
            }
            Copy-Item -LiteralPath $skill.FullName -Destination $skillsDir -Recurse -Force
        }
        $phase = 'ENV_COPY_FAILED'
        if (-not (Test-Path -LiteralPath '.env')) { Copy-Item -LiteralPath '.env.example' -Destination '.env' }
        $envLines = @(Get-Content -LiteralPath '.env')
        if (($envLines | Where-Object { $_ -like 'ASIDE_SKILLS_DIR=*' }).Count -gt 0) {
            $envLines = $envLines | ForEach-Object { if ($_ -like 'ASIDE_SKILLS_DIR=*') { 'ASIDE_SKILLS_DIR=' + $skillsDir } else { $_ } }
            Set-Content -LiteralPath '.env' -Value $envLines
        } else { Add-Content -LiteralPath '.env' -Value ('ASIDE_SKILLS_DIR=' + $skillsDir) }

        $phase = 'DOCTOR_FAILED'
        & $uv.Source run python -m james_launch doctor check --json
        if ($LASTEXITCODE -ne 0) { throw "doctor exit $LASTEXITCODE" }
        $phase = 'ROUTINE_READ_FAILED'
        Write-Output "`nJames: paste the following prompt into a new routine in your Aside account.`n"
        Get-Content -LiteralPath 'skills/james-launch/ROUTINE.md' -Encoding UTF8
    } finally {
        Pop-Location
    }
    exit 0
} catch {
    [Console]::Error.WriteLine(('INSTALL:{0}: {1}' -f $phase, $_.Exception.Message))
    exit 1
}
