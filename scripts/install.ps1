# Install this kit into Claude Code on this machine. Never overwrites: existing skills are skipped.
# Usage:  powershell -ExecutionPolicy Bypass -File scripts\install.ps1
$ErrorActionPreference = 'Stop'
$repo   = Split-Path $PSScriptRoot -Parent
$skills = Join-Path $env:USERPROFILE '.claude\skills'
New-Item -ItemType Directory -Force $skills | Out-Null

Get-ChildItem (Join-Path $repo 'skills') -Directory | ForEach-Object {
    $dst = Join-Path $skills $_.Name
    if (Test-Path $dst) { Write-Host "skip skill (exists): $($_.Name)" }
    else { Copy-Item $_.FullName $dst -Recurse; Write-Host "installed skill: $($_.Name)" }
}

# Third-party skills: download from their source (third-party/skills.json), one clone per repo+ref.
$tp = Join-Path $repo 'third-party\skills.json'
if (Test-Path $tp) {
    $list = (Get-Content $tp -Raw | ConvertFrom-Json).skills
    $tmp  = Join-Path $env:TEMP "agent-kit-3p"
    foreach ($g in ($list | Group-Object repo, ref)) {
        $first = $g.Group[0]
        $todo  = $g.Group | Where-Object { -not (Test-Path (Join-Path $skills $_.name)) }
        if (-not $todo) { $g.Group | ForEach-Object { Write-Host "skip skill (exists): $($_.name)" }; continue }
        $dir = Join-Path $tmp ([guid]::NewGuid())
        # sparse, blob-less clone: fetch only the skill folders, not the whole repository
        $gitArgs = @('-c','advice.detachedHead=false','clone','--depth','1','--filter=blob:none','--sparse','--quiet')
        if ($first.ref) { $gitArgs += @('--branch', $first.ref) }
        git @gitArgs $first.repo $dir
        if ($LASTEXITCODE -eq 0) { git -C $dir sparse-checkout set --no-cone ($todo | ForEach-Object { "/$($_.path)/" }) }
        if ($LASTEXITCODE -ne 0) { Write-Warning "could not download from $($first.repo)"; continue }
        foreach ($t in $todo) {
            Copy-Item (Join-Path $dir $t.path) (Join-Path $skills $t.name) -Recurse
            Write-Host "installed third-party skill: $($t.name) ($($first.repo) $($first.ref))"
        }
        Remove-Item $dir -Recurse -Force
    }
}

$cfg = Get-Content (Join-Path $repo 'plugins\plugins.json') -Raw | ConvertFrom-Json
$cli = Get-Command claude -ErrorAction SilentlyContinue
$cmds = @()
foreach ($m in $cfg.marketplaces.PSObject.Properties) {
    $s = $m.Value.source
    $src = switch ($s.source) {
        'github'    { $s.repo }
        'git'       { $s.url }
        'directory' { Join-Path $repo "plugins\vendor\$($m.Name)" }
    }
    $cmds += "claude plugin marketplace add `"$src`""
}
foreach ($p in $cfg.enabledPlugins.PSObject.Properties) {
    if ($p.Value -and $p.Name -notlike '*@builtin') { $cmds += "claude plugin install $($p.Name)" }
}
if ($cli) {
    foreach ($c in $cmds) { Write-Host "> $c"; Invoke-Expression $c }
} else {
    Write-Warning "'claude' CLI not on PATH. Run these in a terminal where it is:"
    $cmds | ForEach-Object { Write-Host "  $_" }
}
Write-Host "`nStill to do by you: connect Gmail / Google Calendar / Google Sheets in the new account, then ask Claude to recreate routines from routines\routines.json."
