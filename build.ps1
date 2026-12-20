param(
    # debug, release or a profile from Hellfeather.flags.toml.
    [string]$Profile = 'debug',
    [ValidateSet('headless', 'windows', 'web')]
    [string]$Platform = 'headless',
    [string]$DuckRoot = (Join-Path $PSScriptRoot '../Duck')
)
$ErrorActionPreference = 'Stop'
$builder = Join-Path $DuckRoot 'duck.cmd'
if (-not (Test-Path -LiteralPath $builder)) {
    throw "Duck build launcher not found: $builder. Supply -DuckRoot."
}
$manifest = if ($Platform -eq 'web') { 'Hellfeather.Web.dkp' } elseif ($Platform -eq 'windows') { 'Hellfeather.Windows.dkp' } else { 'Hellfeather.dkp' }
if ($Platform -eq 'windows') {
    & (Join-Path $PSScriptRoot '../Quaxel-Engine/configure-vulkan.ps1')
    $rcFile = Join-Path $PSScriptRoot 'Assets/Hellfeather.rc'
    $icoFile = Join-Path $PSScriptRoot 'Assets/Hellfeather.ico'
    $resFile = Join-Path $PSScriptRoot 'Assets/Hellfeather.res'
    $needsRes = (-not (Test-Path -LiteralPath $resFile)) -or
        ((Get-Item -LiteralPath $icoFile).LastWriteTimeUtc -gt (Get-Item -LiteralPath $resFile).LastWriteTimeUtc) -or
        ((Get-Item -LiteralPath $rcFile).LastWriteTimeUtc -gt (Get-Item -LiteralPath $resFile).LastWriteTimeUtc)
    if ($needsRes) {
        $rcTool = Get-Command llvm-rc.exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Source
        if (-not $rcTool -and (Test-Path -LiteralPath 'C:\Program Files\LLVM\bin\llvm-rc.exe')) {
            $rcTool = 'C:\Program Files\LLVM\bin\llvm-rc.exe'
        }
        if (-not $rcTool) {
            $rcTool = Get-Command rc.exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Source
        }
        if (-not $rcTool) { throw 'No Windows resource compiler (llvm-rc.exe or rc.exe) found to embed Hellfeather.ico.' }
        & $rcTool /nologo /I (Join-Path $PSScriptRoot 'Assets') /fo $resFile $rcFile
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
    }
}
# The release server's address and key, from client.env, baked into the build.
& python (Join-Path $PSScriptRoot 'Tools/online_config.py')
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& python (Join-Path $PSScriptRoot '../Quaxel-Engine/Tools/Qvoxc/compile.py') (Join-Path $PSScriptRoot 'Assets') --duck-root $DuckRoot
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if ($Platform -eq 'web') {
    & (Join-Path $PSScriptRoot '../Quaxel-Engine/Tools/Web/build.ps1') -Builder $builder -Manifest (Join-Path $PSScriptRoot $manifest) -Profile $Profile -AssetExtensions '.qvox','.qvoxc','.wav','.ico'
    exit $LASTEXITCODE
}
& $builder build (Join-Path $PSScriptRoot $manifest) --profile $Profile
exit $LASTEXITCODE
