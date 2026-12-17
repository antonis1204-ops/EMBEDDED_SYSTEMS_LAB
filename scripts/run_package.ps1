# PACKAGE από τη γραμμή εντολών (2Β: b4, b10), μετά τη C synthesis του run_csynth.ps1 στον ίδιο φάκελο cli/<σχέδιο>.
# Χρήση: powershell -File run_package.ps1 <φάκελος εξόδου> <σχέδιο> [<σχέδιο> ...]
# Ίδια εντολή με το GUI (gan_base\forward_propagation\logs\forward_propagation.steps.log):
#   vitis-run --mode hls --package --config <cfg> --work_dir forward_propagation
param([string]$Out, [Parameter(ValueFromRemainingArguments)][string[]]$Designs)

$WS  = "C:/Labs/askhsh6_ws"
$RUN = "C:\Xilinx\2026.2\Vitis\bin\vitis-run.bat"
New-Item -ItemType Directory -Force $Out | Out-Null

foreach ($d in $Designs) {
    $work = "$WS/cli/$d"
    Write-Host "== package $d  start $(Get-Date -Format HH:mm:ss)"
    & $RUN --mode hls --package --config "$work/hls_config.cfg" --work_dir "$work/forward_propagation" > "$Out/${d}_package_stdout.txt" 2>&1
    Copy-Item "$work/forward_propagation/logs/hls_run_package.log" "$Out/${d}_package.log" -ErrorAction SilentlyContinue
    $ip = "$work/forward_propagation/hls/impl/ip"
    if (Test-Path "$ip/component.xml") {
        Write-Host "   ok: $ip"
        Write-Host "   driver: $(Test-Path "$ip/drivers/forward_propagation_v1_0/src/xforward_propagation_hw.h")"
    } else { Write-Host "   FAILED, see $Out/${d}_package_stdout.txt" }
}
