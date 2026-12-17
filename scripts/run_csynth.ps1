# C synthesis από τη γραμμή εντολών για τα σχέδια του φακέλου designs (1Γ).
# Χρήση: powershell -File run_csynth.ps1 <φάκελος εξόδου> <σχέδιο> [<σχέδιο> ...]
# Κάθε σχέδιο παίρνει το hls_config.cfg του gan_base (R01), αλλάζουν μόνο οι διαδρομές των αρχείων.
# Προσαρμογή του lab5/scripts/run_csynth.ps1 (top forward_propagation, workspace askhsh6_ws).
param([string]$Out, [Parameter(ValueFromRemainingArguments)][string[]]$Designs)

$WS   = "C:/Labs/askhsh6_ws"
$Base = Join-Path $PSScriptRoot "..\runs\R01_1A_base\hls_config.cfg"
$VPP  = "C:\Xilinx\2026.2\Vitis\bin\v++.bat"
New-Item -ItemType Directory -Force $Out | Out-Null

foreach ($d in $Designs) {
    $work = "$WS/cli/$d"
    New-Item -ItemType Directory -Force $work | Out-Null
    $cfg = "$work/hls_config.cfg"
    (Get-Content $Base) -replace '\.\./designs/base/', "$WS/designs/$d/" | Set-Content -Encoding ascii $cfg
    $t0 = Get-Date
    Write-Host "== $d  start $(Get-Date $t0 -Format HH:mm:ss)"
    & $VPP -c --mode hls --config $cfg --work_dir "$work/forward_propagation" > "$Out/${d}_vpp_stdout.txt" 2>&1
    $min = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    Copy-Item "$work/forward_propagation/logs/hls_compile.log" "$Out/$d.log" -ErrorAction SilentlyContinue
    $rpt = "$work/forward_propagation/hls/syn/report"
    if (Test-Path "$rpt/forward_propagation_csynth.rpt") {
        Copy-Item "$rpt/csynth.rpt" "$Out/${d}_csynth_full.rpt"
        Copy-Item "$rpt/forward_propagation_csynth.rpt" "$Out/${d}_csynth.rpt"
        Copy-Item "$rpt/forward_propagation_csynth.xml" "$Out/${d}_csynth.xml"
        Copy-Item $cfg "$Out/${d}_hls_config.cfg"
        Write-Host "   ok, $min min"
    } else { Write-Host "   FAILED after $min min, see $Out/$d.log and ${d}_vpp_stdout.txt" }
}
