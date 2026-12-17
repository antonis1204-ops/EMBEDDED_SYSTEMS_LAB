# C simulation από τη γραμμή εντολών για τα σχέδια του φακέλου designs (δοκιμές bits του 2).
# Χρήση: powershell -File run_csim.ps1 <φάκελος εξόδου> <σχέδιο> [<σχέδιο> ...]
# Κάθε σχέδιο παίρνει το hls_config.cfg του knn_base (R01), αλλάζουν μόνο οι διαδρομές των αρχείων.
param([string]$Out, [Parameter(ValueFromRemainingArguments)][string[]]$Designs)

$WS   = "C:/Labs/askhsh5_ws"
$Base = Join-Path $PSScriptRoot "..\runs\R01_1A_base\hls_config.cfg"
$RUN  = "C:\Xilinx\2026.2\Vitis\bin\vitis-run.bat"
New-Item -ItemType Directory -Force $Out | Out-Null

foreach ($d in $Designs) {
    $work = "$WS/cli/$d"
    New-Item -ItemType Directory -Force $work | Out-Null
    $cfg = "$work/hls_config.cfg"
    (Get-Content $Base) -replace '\.\./designs/base/', "$WS/designs/$d/" | Set-Content -Encoding ascii $cfg
    Write-Host "== $d  $(Get-Date -Format HH:mm:ss)"
    & $RUN --mode hls --csim --config $cfg --work_dir "$work/calcDistancesHW" | Out-Null
    $log = "$work/calcDistancesHW/hls/csim/report/calcDistancesHW_csim.log"
    if (Test-Path $log) {
        Copy-Item $log "$Out/${d}_csim.log"
        Copy-Item $cfg "$Out/${d}_hls_config.cfg"
        Select-String -Path $log -Pattern "Correct =|CSim done|ERROR" | ForEach-Object { Write-Host "   $($_.Line.Trim())" }
    } else { Write-Host "   FAILED (no csim log)" }
}
