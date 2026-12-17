# C synthesis από τη γραμμή εντολών για τα σχέδια του φακέλου designs (1Δ).
# Χρήση: powershell -File run_csynth.ps1 <φάκελος εξόδου> <σχέδιο> [<σχέδιο> ...]
# Κάθε σχέδιο παίρνει το hls_config.cfg του knn_base (R01), αλλάζουν μόνο οι διαδρομές των αρχείων.
param([string]$Out, [Parameter(ValueFromRemainingArguments)][string[]]$Designs)

$WS   = "C:/Labs/askhsh5_ws"
$Base = Join-Path $PSScriptRoot "..\runs\R01_1A_base\hls_config.cfg"
$VPP  = "C:\Xilinx\2026.2\Vitis\bin\v++.bat"
New-Item -ItemType Directory -Force $Out | Out-Null

foreach ($d in $Designs) {
    $work = "$WS/cli/$d"
    New-Item -ItemType Directory -Force $work | Out-Null
    $cfg = "$work/hls_config.cfg"
    (Get-Content $Base) -replace '\.\./designs/base/', "$WS/designs/$d/" | Set-Content -Encoding ascii $cfg
    Write-Host "== $d  $(Get-Date -Format HH:mm:ss)"
    & $VPP -c --mode hls --config $cfg --work_dir "$work/calcDistancesHW" | Out-Null
    Copy-Item "$work/calcDistancesHW/logs/hls_compile.log" "$Out/$d.log" -ErrorAction SilentlyContinue
    $rpt = "$work/calcDistancesHW/hls/syn/report"
    if (Test-Path "$rpt/calcDistancesHW_csynth.rpt") {
        Copy-Item "$rpt/csynth.rpt" "$Out/${d}_csynth_full.rpt"
        Copy-Item "$rpt/calcDistancesHW_csynth.rpt" "$Out/${d}_csynth.rpt"
        Copy-Item "$rpt/calcDistancesHW_csynth.xml" "$Out/${d}_csynth.xml"
        Copy-Item $cfg "$Out/${d}_hls_config.cfg"
        Write-Host "   ok"
    } else { Write-Host "   FAILED, see $Out/$d.log" }
}
