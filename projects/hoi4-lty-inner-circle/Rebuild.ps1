#requires -Version 7.0
$ErrorActionPreference='Stop'
$oldLocal=$env:LOCALAPPDATA
$oldUTF8=$env:PYTHONUTF8
Push-Location -LiteralPath $PSScriptRoot
try {
    $env:LOCALAPPDATA = Join-Path (Split-Path -Parent $PSScriptRoot) 'hoi4\.local'
    $env:PYTHONUTF8='1'
    $cli=Join-Path $HOME '.codex\skills\hoi4-mod-maker\bin\windows-x64\hoi4skill.exe'
    $game=(Get-Content -LiteralPath "$env:LOCALAPPDATA\environment.json" -Raw | ConvertFrom-Json).root
    $mod=Join-Path $PSScriptRoot 'mod'
    function Invoke-CircleCompiler([string]$ToolName) {
        & python3.13 -B "tools/$ToolName.py" @args
        if ($LASTEXITCODE) {throw "Failed: $ToolName"}
    }
    function Invoke-CircleCheck {
        & $cli @args
        if ($LASTEXITCODE) {throw "Failed: $($args[0])"}
    }
    Invoke-CircleCheck doctor-skill-install
    foreach ($step in 'spec','engine','modifiers','rewards','test_engine','test_rewards') {Invoke-CircleCompiler $step}
    Invoke-CircleCompiler modifiers --test
    foreach ($step in 'tooltip','gui','panels','cards') {Invoke-CircleCompiler $step}
    foreach ($step in 'relief_slice','pack','notice_art','completion','notice_proof','icon_catalog','preview','test_links','audit','test_event_icons','test_completion','test_manual','test_gain','test_balance') {Invoke-CircleCompiler $step}
    Invoke-CircleCheck validate $mod --game-root $game --strict-code-index --output "$PSScriptRoot\build\validation.json"
    Invoke-CircleCheck logic-audit $mod --output "$PSScriptRoot\build\logic.json"
    Invoke-CircleCheck loc-audit $mod --max-items 2000 --output "$PSScriptRoot\build\loc.json"
    Invoke-CircleCheck gfx-audit $mod --output "$PSScriptRoot\build\gfx.json"
    Invoke-CircleCompiler release
    Invoke-CircleCompiler relief_archive
    # Only the comparison sheet depends on the previous release ZIP.
    if (Test-Path -LiteralPath 'dist/LTY-70-Icons-1.1.1.zip') {
        $descriptor = Get-Content -LiteralPath 'mod/descriptor.mod' -Raw
        $version = [regex]::Match($descriptor,'(?m)^version="([^"]+)"').Groups[1].Value
        Invoke-CircleCompiler expression_proof --after $version
    }
} finally {
    $env:LOCALAPPDATA=$oldLocal
    $env:PYTHONUTF8=$oldUTF8
    Pop-Location
}
