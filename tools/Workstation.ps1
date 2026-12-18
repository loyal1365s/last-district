param([string]$EngineRoot, [string]$Blender)
# Read-only. Emit JSON to stdout. No registry writes, installs or environment changes.
$os = Get-CimInstance Win32_OperatingSystem
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$vs = @()
if (Test-Path $vswhere) {
    foreach ($instance in (& $vswhere -products '*' -all -format json | ConvertFrom-Json)) {
        if ($instance.installationPath) {
            $vs += [ordered]@{
                Version=$instance.installationVersion
                MSVC=@(Get-ChildItem "$($instance.installationPath)\VC\Tools\MSVC\*\bin\Hostx64\x64\cl.exe" -ErrorAction SilentlyContinue | ForEach-Object FullName)
            }
        }
    }
}
$engines=@()
$roots=@($EngineRoot)
$manifest="$env:ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat"
if (Test-Path $manifest) {
    $roots+=@((Get-Content $manifest -Raw | ConvertFrom-Json).InstallationList | Where-Object {$_.AppName -like 'UE_*'} | ForEach-Object InstallLocation)
}
$roots+=@(Get-ChildItem "$env:ProgramFiles\Epic Games\UE_*" -Directory -ErrorAction SilentlyContinue | ForEach-Object FullName)
foreach ($root in ($roots | Where-Object {$_} | Sort-Object -Unique)) {
    $version="$root\Engine\Build\Build.version"
    if (Test-Path $version) {
        $v=Get-Content $version -Raw | ConvertFrom-Json
        $engines+=[ordered]@{Root=$root;Version="$($v.MajorVersion).$($v.MinorVersion).$($v.PatchVersion)";Editor=(Test-Path "$root\Engine\Binaries\Win64\UnrealEditor.exe");UAT=(Test-Path "$root\Engine\Build\BatchFiles\RunUAT.bat")}
    }
}
$blenders=@($Blender)
$blenders+=@(Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender*\blender.exe" -ErrorAction SilentlyContinue | ForEach-Object FullName)
if (Get-Command blender.exe -ErrorAction SilentlyContinue) {$blenders+=(Get-Command blender.exe).Source}
$kit=(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows Kits\Installed Roots' -ErrorAction SilentlyContinue).KitsRoot10
[ordered]@{
    OS=$os.Caption
    Build=$os.BuildNumber
    Architecture=$os.OSArchitecture
    CPU=@(Get-CimInstance Win32_Processor | Select-Object -Property @('Name','NumberOfCores','NumberOfLogicalProcessors'))
    InstalledBytes=(Get-CimInstance Win32_PhysicalMemory | Measure-Object Capacity -Sum).Sum
    Adapters=@(Get-CimInstance Win32_VideoController | Select-Object -Property @('Name','DriverVersion'))
    Nvidia=if (Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue) {& nvidia-smi.exe "--query-gpu=index,name,memory.total,driver_version" --format=csv}
    Drives=@(Get-Partition | Where-Object DriveLetter | ForEach-Object {
        $drive=$_.DriveLetter
        $disk=Get-Disk -Number $_.DiskNumber
        $media=Get-PhysicalDisk | Where-Object {$_.DeviceId -eq $disk.Number -and $_.FriendlyName -eq $disk.FriendlyName}
        [ordered]@{Drive=$drive;FreeBytes=(Get-Volume -DriveLetter $drive).SizeRemaining;Media="$($media.MediaType)"}
    })
    Engines=$engines
    VisualStudio=$vs
    SDK=if ($kit) {Get-ChildItem "$kit\Include\*\um\Windows.h" | ForEach-Object FullName}
    Blender=@($blenders | Where-Object {$_} | Sort-Object -Unique | ForEach-Object {& $_ --version | Select-Object -First 1})
    Git=if (Get-Command git.exe -ErrorAction SilentlyContinue) {git.exe --version}
    LFS=if (Get-Command git-lfs.exe -ErrorAction SilentlyContinue) {git-lfs.exe version}
} | ConvertTo-Json -Depth 6
