param([Parameter(Mandatory=$true)][string]$Godot)
$ErrorActionPreference = 'Stop'
$Godot = (Resolve-Path $Godot).Path
$src = Split-Path $PSScriptRoot -Parent
$out = Join-Path $env:TEMP ("Berth07-" + [guid]::NewGuid().ToString("N"))
$stage = Join-Path $out 'stage'
New-Item -ItemType Directory -Path "$stage\benchmark","$stage\reborn" | Out-Null
Write-Host "Internal evidence directory $out"
Copy-Item "$PSScriptRoot\*.gd","$PSScriptRoot\*.tscn","$PSScriptRoot\*.gdshader" "$stage\benchmark"
Copy-Item "$src\reborn\fa.ttf" "$stage\reborn"
Copy-Item "$src\export_presets.cfg" $stage
$cfg = (Get-Content "$src\project.godot" -Raw).Replace('res://Night.tscn','res://benchmark/Berth.tscn').Replace('viewport_width=1280','viewport_width=1920').Replace('viewport_height=720','viewport_height=1080')
if (!$cfg.Contains('res://benchmark/Berth.tscn')) { throw 'Entry point mismatch' }
$cfg=$cfg.Replace('window/stretch/mode="canvas_items"','window/stretch/mode="canvas_items"')
# Keep logical HUD coordinates while requesting a 1080p client area.
$cfg=$cfg.Replace('viewport_width=1920','viewport_width=1280').Replace('viewport_height=1080','viewport_height=720')
[IO.File]::WriteAllText("$stage\project.godot",$cfg)
function Invoke-Checked([string]$program,[string]$arguments,[string]$log) {
    $proc=Start-Process -FilePath $program -ArgumentList "$arguments --log-file ""$log""" -WorkingDirectory $stage -PassThru
    if (!$proc.WaitForExit(300000)) { throw "Timeout $log" }
    if ($proc.ExitCode -ne 0 -or !(Test-Path $log)) {throw "Execution failed $log"}
    if (Select-String -Path $log -Pattern 'ERROR:|SCRIPT ERROR|SHADER ERROR' -Quiet) {throw "Inspect $log"}
}
$old=$env:LD_CAPTURE
try {
    $env:LD_CAPTURE=$null
    Invoke-Checked $Godot '--headless --editor --import' "$out\import.log"
    $exe="$out\Berth07.exe"
    Invoke-Checked $Godot "--headless --editor --export-release Windows ""$exe""" "$out\export.log"
    if (!(Test-Path "$out\Berth07.pck")) {throw 'Missing PCK'}
    $results=@()
    foreach ($method in @('gl_compatibility','forward_plus')) {
        $env:LD_CAPTURE="$out\$method"
        Invoke-Checked $exe "--rendering-method $method --resolution 1920x1080 --disable-vsync" "$out\$method.log"
        foreach ($view in @('street','waterfront','gate','warehouse')) {
            $sample=Get-Content "$out\$method\$view.json" -Raw | ConvertFrom-Json
            if ($sample.renderer -ne $method -or $sample.frame_us.Count -ne 240 -or (Get-Item "$out\$method\$view.png").Length -lt 1000) {throw "Unusable sample $method $view"}
            $ms=@($sample.frame_us | Sort-Object)
            $results+=[pscustomobject]@{Renderer=$method;View=$view;GPU=$sample.gpu;FPS=1000000/($ms|Measure-Object -Average).Average;P99ms=$ms[237]/1000;EstimatedVideoBytes=$sample.estimated_video_bytes;DrawCalls=$sample.draw_calls}
        }
    }
    $results|Export-Csv "$out\comparison.csv" -NoTypeInformation
    $results|Format-Table
    Write-Host "Internal review only. Open $out and inspect the PNGs. Launch Berth07.exe without arguments to walk."
} finally { $env:LD_CAPTURE=$old }
