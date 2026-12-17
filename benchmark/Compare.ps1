param([Parameter(Mandatory=$true)][string]$Godot, [switch]$StudyOnly)
$ErrorActionPreference = 'Stop'
$Godot = (Resolve-Path $Godot).Path
$src = Split-Path $PSScriptRoot -Parent
$out = Join-Path $env:TEMP ("Berth07-" + [guid]::NewGuid().ToString("N"))
$stage = Join-Path $out 'stage'
New-Item -ItemType Directory -Path "$stage\benchmark","$stage\reborn" | Out-Null
Write-Host "Internal evidence directory $out"
Copy-Item "$PSScriptRoot\*.gd","$PSScriptRoot\*.tscn","$PSScriptRoot\*.gdshader" "$stage\benchmark"
if (Test-Path "$PSScriptRoot\cast") {
    Copy-Item "$PSScriptRoot\cast" "$stage\benchmark" -Recurse
}
if (!$StudyOnly) {
    foreach ($role in @('mara','foreman','courier','watch')) {
        if (!(Test-Path "$stage\benchmark\cast\$role.tscn")) {throw "Missing $role. No candidate evaluation allowed."}
    }
}
Copy-Item "$src\reborn\OFL.txt" $out
$maps=@{
    diff='28f5ba8690553f192c0e5e1a5ff40f34765b4b93f4cc7059b1a3e9c795b6c28c'
    nor_gl='ffe49db71a0fd34c1e259625df66a302a237597d6ef655307987ec4e45bc6f21'
    arm='ed70e88640e4ed51cf1c3e57cb20db26983599b20b867c2526439e3a2c849fea'
}
foreach ($key in $maps.Keys) {
    $target="$stage\benchmark\$key.jpg"
    Invoke-WebRequest -UseBasicParsing -Uri "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_${key}_2k.jpg" -OutFile $target
    if ((Get-FileHash $target -Algorithm SHA256).Hash -ne $maps[$key]) {throw "Invalid texture $key"}
}
Copy-Item "$src\reborn\fa.ttf" "$stage\reborn"
Copy-Item "$src\export_presets.cfg" $stage
$cfg = (Get-Content "$src\project.godot" -Raw).Replace('res://Night.tscn','res://benchmark/Berth.tscn')
if (!$cfg.Contains('res://benchmark/Berth.tscn')) { throw 'Entry point mismatch' }
[IO.File]::WriteAllText("$stage\project.godot",$cfg)
function Invoke-Checked([string]$program,[string]$arguments,[string]$log) {
    $proc=Start-Process -FilePath $program -ArgumentList "$arguments --log-file ""$log""" -WorkingDirectory $stage -PassThru
    if (!$proc.WaitForExit(600000)) { $proc.Kill()
        throw "Timeout $log" }
    if ($proc.ExitCode -ne 0 -or !(Test-Path $log)) {throw "Execution failed $log"}
    if (Select-String -Path $log -Pattern 'ERROR:|SCRIPT ERROR|SHADER ERROR' -Quiet) {throw "Inspect $log"}
}
Add-Type -AssemblyName System.Drawing
$old=$env:LD_CAPTURE
$oldRoute=$env:LD_ROUTE
$env:LD_ROUTE=$null
$controllers=@(Get-CimInstance Win32_VideoController | Select-Object -Property @('Name','DriverVersion','PNPDeviceID'))
if (!$controllers.Count) {throw 'No GPU inventory'}
$controllers | ConvertTo-Json | Set-Content "$out\drivers.json"
Get-FileHash $Godot | Out-File "$out\editor.txt"
try {
    $env:LD_CAPTURE=$null
    Invoke-Checked $Godot '--headless --editor --import' "$out\import.log"
    $exe="$out\Berth07.exe"
    Invoke-Checked $Godot "--headless --editor --export-release Windows ""$exe""" "$out\export.log"
    if (!(Test-Path "$out\Berth07.pck")) {throw 'Missing PCK'}
    Get-FileHash $exe,"$out\Berth07.pck" | Out-File "$out\hashes.txt"
    $results=@()
    $gpu=$null
    foreach ($method in @('gl_compatibility','forward_plus')) {
        $base="--rendering-method $method --resolution 1920x1080 --disable-vsync"
        foreach ($mode in @('static','moving')) {
            $env:LD_ROUTE=if ($mode -eq 'moving') {'1'} else {'0'}
            $dir="$out\$method-$mode"
            $env:LD_CAPTURE=$dir
            Invoke-Checked $exe $base "$dir.log"
            if (!(Select-String -Path "$dir.log" -Pattern BERTH_PBR_2048 -Quiet)) {throw "Missing PBR surface"}
            $views=if ($mode -eq 'moving') {'moving'} else {'street','waterfront','gate','warehouse'}
            foreach ($view in $views) {
                $sample=Get-Content "$dir\$view.json" -Raw | ConvertFrom-Json
                if (!$gpu) {$gpu=$sample.gpu}
                if (!$gpu -or $sample.gpu -ne $gpu -or $sample.renderer -ne $method -or $sample.view -ne $view) {throw "Adapter or view mismatch $dir"}
                $img=[System.Drawing.Image]::FromFile("$dir\$view.png")
                try {
                    if ($img.Width -ne 1920 -or $img.Height -ne 1080) {throw "Invalid resolution $dir"}
                } finally {$img.Dispose()}
                if ($mode -eq 'moving' -and !$StudyOnly -and !$sample.cast_active) {throw "Inactive cast"}
                $us=@($sample.frame_us | ForEach-Object {[double]$_} | Sort-Object)
                $n=$us.Count
                if ($n -lt 100 -or $us[0] -le 0) {throw "Insufficient valid samples $dir"}
                if ($mode -eq 'static' -and $n -ne 240) {throw "Incomplete static run $dir"}
                if ($mode -eq 'moving' -and ($sample.ticks -ne 640 -or $sample.distance -lt 40)) {throw "Short route $dir"}
                $slow=$us | Select-Object -Last ([int][math]::Ceiling($n/100.0))
                $results+=[pscustomobject]@{
                    StudyOnly=[bool]$StudyOnly
                    Renderer=$method
                    View=$view
                    GPU=$gpu
                    Frames=$n
                    FPS=1000000/($us|Measure-Object -Average).Average
                    Low1Percent=1000000/($slow|Measure-Object -Average).Average
                    P99ms=$us[[int][math]::Ceiling($n*.99)-1]/1000
                    EstimatedVideoBytes=$sample.estimated_video_bytes
                    DrawCalls=$sample.draw_calls
                }
            }
        }
        # Recording runs on a separate clock. Never pool its samples with timings.
        $env:LD_CAPTURE="$out\$method-film"
        $movie="$out\$method.avi"
        Invoke-Checked $exe "$base --fixed-fps 30 --write-movie `"$movie`"" "$out\$method-film.log"
        if ((Get-Item $movie).Length -lt 65536) {throw "Missing film $method"}
    }
    $results|Export-Csv "$out\comparison.csv" -NoTypeInformation
    $results|Format-Table
    Write-Host "Pending manual film and GPU driver review in $out"
} finally {
    $env:LD_CAPTURE=$old
    $env:LD_ROUTE=$oldRoute
}
