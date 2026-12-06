# Rebuilds Hellfeather and renders a fixed set of music samples into one
# folder, so changes to the score (Quaxel's Source/Core/Music) or the palettes
# (Source/Audio/MusicPalettes.dk) can be heard side by side. Each sample is a WAV and
# a .txt of the sections and events the export printed, with their times.
#
#     ./Tools/Music/render-samples.ps1
#     ./Tools/Music/render-samples.ps1 -Seconds 90 -Seed 7 -OutDir Renders/music-b
#     ./Tools/Music/render-samples.ps1 -NoBuild -Only ravenford,mill
#
# Every sample uses the same seed, so two runs differ only where the code does.
param(
    [ValidateSet('debug', 'release')]
    [string]$Profile = 'debug',
    [int]$Seconds = 180,
    [int]$Seed = 1,
    [string]$OutDir = (Join-Path $PSScriptRoot '../../Renders/music-samples'),
    # Skip the build and use the exe as it is.
    [switch]$NoBuild,
    # Render only the samples with these names.
    [string[]]$Only
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '../..')

# Name, then the export's options. The fight runs from second 60 to 100 and
# every enemy in it dies, so each sample has calm, a fight and its aftermath.
$samples = @(
    @{ Name = 'menu';      Args = @('--zone', 'menu') },
    @{ Name = 'ravenford'; Args = @('--zone', 'Ravenford') },
    @{ Name = 'fenmarch';  Args = @('--zone', 'Fenmarch', '--enemies', '4', '--rank', 'Normal') },
    @{ Name = 'mill';      Args = @('--zone', 'HobbsMill', '--enemies', '5', '--rank', 'Magic') },
    @{ Name = 'deep';      Args = @('--zone', 'UndercroftDeep', '--enemies', '1', '--rank', 'Unique', '--health', '0.4') }
)
if ($Only) {
    $wanted = $Only | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim().ToLower() }
    $samples = @($samples | Where-Object { $wanted -contains $_.Name })
    if (-not $samples) { throw "No sample is named $($Only -join ', ')" }
}

if (-not $NoBuild) {
    & (Join-Path $root 'build.ps1') -Profile $Profile -Platform headless
    if ($LASTEXITCODE) { throw "Build failed ($LASTEXITCODE)" }
}
$exe = Join-Path $root ".duck/build/$Profile/Hellfeather.exe"
if (-not (Test-Path -LiteralPath $exe)) { throw "Not built: $exe" }

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path

# From the project folder, where the game finds its assets (the recorded
# instruments in Assets/Sounds/Instruments among them).
Push-Location $root
try {
    $number = 0
    foreach ($sample in $samples) {
        $number++
        $base = Join-Path $OutDir ('{0:D2}-{1}' -f $number, $sample.Name)
        $wav = "$base.wav"
        $log = "$base.txt"
        Write-Host "[$number/$($samples.Count)] $($sample.Name)"
        $started = Get-Date
        $output = & $exe --export-music $wav @($sample.Args) --seconds $Seconds --seed $Seed
        $code = $LASTEXITCODE
        $output | ForEach-Object { "$_" } | Set-Content -LiteralPath $log -Encoding utf8
        if ($code) {
            $output | ForEach-Object { Write-Host "    $_" }
            throw "Export of $($sample.Name) failed ($code)"
        }
        Write-Host ('    {0} ({1:N0} s)' -f $wav, ((Get-Date) - $started).TotalSeconds)
    }
}
finally { Pop-Location }
Write-Host "Wrote $($samples.Count) samples to $OutDir"
