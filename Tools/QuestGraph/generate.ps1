# Builds the game headless, plays the story through with its own quest code
# (Source/Dev/QuestExport.dk) and writes the quest graph's data beside the
# page: quests.json, and quests.js, which index.html loads, so the page opens
# straight from disk. Run it after changing a quest, a reward or the cast.
#
#     Tools/QuestGraph/generate.ps1            # build, export, open the page
#     Tools/QuestGraph/generate.ps1 -NoBuild   # export with the last build
#     Tools/QuestGraph/generate.ps1 -NoOpen
#
# The walk takes a few minutes in a debug build. Debug, since a release build
# of Hellfeather needs far more memory to compile.
param(
    [switch]$NoBuild,
    [switch]$NoOpen,
    [string]$DuckRoot = (Join-Path $PSScriptRoot '../../../Duck')
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '../..')
$here = $PSScriptRoot
# Native tools write warnings to stderr; Windows PowerShell would stop on them.
# Their exit codes are checked instead.
$ErrorActionPreference = 'Continue'
if (-not $NoBuild) {
    & (Join-Path $DuckRoot 'duck.cmd') build (Join-Path $root 'Hellfeather.dkp') --profile debug
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
}
$exe = Join-Path $root '.duck/build/debug/Hellfeather.exe'
if (-not (Test-Path -LiteralPath $exe)) { throw "No headless build at $exe. Run without -NoBuild." }
$json = Join-Path $here 'quests.json'
Push-Location $root
try {
    & $exe --export-quests $json
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
} finally { Pop-Location }
$text = [IO.File]::ReadAllText($json)
[IO.File]::WriteAllText((Join-Path $here 'quests.js'), "window.HELLFEATHER_QUESTS = $text;`n", (New-Object Text.UTF8Encoding $false))
Write-Host "Wrote $json and quests.js"
if (-not $NoOpen) { Start-Process (Join-Path $here 'index.html') }
