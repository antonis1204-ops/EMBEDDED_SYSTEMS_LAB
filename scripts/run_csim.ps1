# C simulation από τη γραμμή εντολών για τα σχέδια του φακέλου designs (2Β, 2Γ).
# Χρήση: powershell -File run_csim.ps1 <φάκελος εξόδου> <σχέδιο> [<σχέδιο> ...]
# Κάθε σχέδιο παίρνει το hls_config.cfg του gan_base (R01), αλλάζουν μόνο οι διαδρομές των αρχείων.
# Προσαρμογή του lab5/scripts/run_csim.ps1· ίδια εντολή με το GUI (forward_propagation.steps.log του gan_base).
param([string]$Out, [Parameter(ValueFromRemainingArguments)][string[]]$Designs)

$WS   = "C:/Labs/askhsh6_ws"
$Base = Join-Path $PSScriptRoot "..\runs\R01_1A_base\hls_config.cfg"
$RUN  = "C:\Xilinx\2026.2\Vitis\bin\vitis-run.bat"
New-Item -ItemType Directory -Force $Out | Out-Null

foreach ($d in $Designs) {
    $work = "$WS/cli/$d"
    New-Item -ItemType Directory -Force $work | Out-Null
    $cfg = "$work/hls_config.cfg"
    (Get-Content $Base) -replace '\.\./designs/base/', "$WS/designs/$d/" | Set-Content -Encoding ascii $cfg
    Write-Host "== csim $d  start $(Get-Date -Format HH:mm:ss)"
    & $RUN --mode hls --csim --config $cfg --work_dir "$work/forward_propagation" > "$Out/${d}_csim_stdout.txt" 2>&1
    $log = "$work/forward_propagation/hls/csim/report/forward_propagation_csim.log"
    if (Test-Path $log) {
        Copy-Item $log "$Out/${d}_csim.log"
        Copy-Item $cfg "$Out/${d}_hls_config.cfg"
        Select-String -Path $log -Pattern "BITS =|Max pixel|MSE|PSNR|NOTE|TEST|CSim done|ERROR" | ForEach-Object { Write-Host "   $($_.Line.Trim())" }
    } else { Write-Host "   FAILED (no csim log), see $Out/${d}_csim_stdout.txt" }
}
