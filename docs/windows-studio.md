# Phase 1A · Windows acceptance record

Status — source prepared, workstation and rendered results pending. No avatar or garment work authorized by this gate.

## Inventory first

The connected session ran Debian 13 x86-64, kernel 6.18.64, Xeon Platinum 8573C, 9 logical processors available, 9.7 GiB RAM and 17 GiB free on a 20 GiB volume. Physical core count and SSD type unknown. No GPU devices or nvidia-smi exposed. Git 2.56.1, Git LFS 3.6.1 and Blender 4.3.2 found. UnrealEditor and Build.version were not found. No Windows, DX12, MSVC, MSBuild, dotnet or Windows SDK validation. This is not the target.

On the actual workstation run the following in PowerShell at the repository root. Save the output outside Git. No installer, execution policy change or global LFS setup is part of this workflow.

```powershell
.\tools\Workstation.ps1 -EngineRoot 'C:\Program Files\Epic Games\UE_5.8'
git status --short --branch
git lfs version
git check-attr filter -- app/FittingRoom/Content/Test.uasset
```

Supply -Blender with an executable path for a custom installation. Missing values mean unknown. Cross-check drive media in Windows storage information, Visual Studio components in the installer inventory and the active GPU, dedicated VRAM and driver in dxdiag and Task Manager. The target is RTX 2060 with 8 GB dedicated at native 1920×1080. Do not substitute shared memory. Record the exact adapter name and flag any discrepancy. Do not install or change anything automatically.

## Editor, shaders and package

The descriptor selects the 5.8 family. Only Build.version 5.8.4 is accepted here. Use [the selected Windows toolchain](decision.md) and check the compiler and SDK actually selected in the build log. Stop on mismatches. Commands below write build products to ignored paths.

```powershell
$ue='C:\Program Files\Epic Games\UE_5.8\Engine'
$v=Get-Content "$ue\Build\Build.version" -Raw | ConvertFrom-Json
if ("$($v.MajorVersion).$($v.MinorVersion).$($v.PatchVersion)" -ne '5.8.4') { throw 'Require UE 5.8.4' }
$p=(Resolve-Path '.\app\FittingRoom\VirtualFittingRoom.uproject').Path
& "$ue\Build\BatchFiles\Build.bat" VirtualFittingRoomEditor Win64 Development "-Project=$p" -WaitMutex
if ($LASTEXITCODE) { throw 'Editor target failed' }
& "$ue\Binaries\Win64\UnrealEditor.exe" $p -dx12 -log
```

Wait for shader compilation. Inspect Output Log for D3D12RHI, SM6, adapter selection, dedicated memory, shader compilation failures and default material fallbacks. Start Play In Editor. The studio is spawned by StudioMode on the engine Entry map. The edit viewport alone will not display it. Verify the camera remains active. Close the editor before cooking.

```powershell
& "$ue\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$p" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -archive "-archivedirectory=$PWD\dist"
if ($LASTEXITCODE) { throw 'Packaging failed' }
& '.\dist\Windows\VirtualFittingRoom.exe' -dx12 -windowed -ResX=1920 -ResY=1080 -NoVSync -log -ExecCmds="r.ScreenPercentage 100"
```

Check the actual staging directory if UAT uses a different archive layout. Verify clean start offline on both Windows versions, including engine basic shapes and materials in the cooked pack. No packaging result has been obtained.

## Inspection and measurements

1 returns to full length. 2 targets face height. 3 targets the reference sphere. A/D orbit and W/S dolly. L switches key colour. Inspect floor contact shadows, backdrop seams, falloff, highlights and screen-space reflection dropout. The sphere uses the engine stock surface. It provides a light-response reference only. Calibrated metal and roughness swatches, validated exposure and shadow softness remain pending. Raster rectangle lights do not guarantee physically accurate area shadows.

Capture native-resolution images of all three views in both lighting states using Unreal's screenshot command. Include exact build SHA, adapter, driver, OS, RHI, active scalability values and screen percentage. Store images with logs outside source control. Do not score visual quality without inspecting the frames.

Close overlays and other GPU-intensive work. Confirm native 100 percent scale, no frame cap or VSync and 1920×1080 client size. Run the following in a second PowerShell console with the actual adapter index. Stop with Ctrl+C after all runs.

```powershell
nvidia-smi.exe -i 0 "--query-gpu=timestamp,name,utilization.gpu,memory.used,memory.total" --format=csv -l 1
```

In Performance Monitor record Process → Working Set - Private for the actual running process ID plus GPU Process Memory → Dedicated Usage at one-second intervals. NVIDIA samples are adapter-wide. Preserve timestamps, distinguish these from per-process metrics and mark unsupported counters unavailable.

Press B once per trial. The path resets to neutral, warms for 15 seconds and runs four 15-second inspection cycles. The viewport must remain 1920×1080. Use three uninterrupted trials per quality profile. Saved contains per-run CSV files and Logs contains matching identifiers, average FPS (1000 divided by mean interval in ms), median and nearest-rank P99. These are wall-clock game tick intervals, not GPU execution times. Align hardware samples to the final 60 seconds ending at the completion log. Discard interrupted runs and retain the reason. Check presentation pacing separately with a frame capture tool if available.

| Evidence | Windows 10 | Windows 11 |
|---|---|---|
| Editor / DX12 / shaders / packaged launch | Pending | Pending |
| Neutral and warm frames | Pending | Pending |
| FPS / median ms / P99 ms | Unmeasured | Unmeasured |
| GPU utilization / dedicated VRAM / process RAM | Unmeasured | Unmeasured |

Target approximately 60 FPS. Evaluate 16.7 ms median and 33.3 ms P99 as proposed thresholds. Empty studio timings cannot predict dressed-avatar performance. Keep Phase 1A open until real captures, package logs and timing traces have been reviewed.
