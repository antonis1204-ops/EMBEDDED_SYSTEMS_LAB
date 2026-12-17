# Bitstreams 3 και 4 (2Β) σε batch mode: αντίγραφο ενός έτοιμου project του Vivado με άλλο HLS IP (Α6).
# Ό,τι κάνει ο φοιτητής στο GUI (lab5/runs/ΣΕΙΡΑ_ΕΡΓΑΣΙΑΣ.md): Save As, νέα διαδρομή στο IP repository,
# Report IP Status -> Upgrade, Generate Bitstream.
# Χρήση: vivado -mode batch -source make_bitstream.tcl -tclargs <src.xpr> <νέο όνομα> <φάκελος του νέου project> <IP repository> <1|0>
#   το τελευταίο: 1 = και bitstream, 0 = μόνο αντίγραφο και Upgrade (δοκιμή)
lassign $argv src name dir repo run

# Σε batch mode το Vivado βλέπει την πλακέτα μόνο έτσι (runs/R00_setup, F04 της 5ης σ.4)
set_param board.repoPaths [list "C:/Labs/aup-zu3-bsp-master/board-files"]

# Το αρχικό project ανοίγει μόνο για ανάγνωση και δεν αλλάζει
open_project -read_only $src
save_project_as -exclude_run_results $name $dir
set out $dir   ;# το save_project_as γράφει το project μέσα στο $dir, χωρίς υποφάκελο

set_property ip_repo_paths [list $repo] [current_project]
update_ip_catalog -rebuild
report_ip_status -file [file join $out ip_status_before.txt]

open_bd_design [get_files design_1.bd]
upgrade_ip -log [file join $out ip_upgrade.log] [get_bd_cells -filter {VLNV =~ "xilinx.com:hls:*"}]
validate_bd_design
save_bd_design
report_ip_status -file [file join $out ip_status_after.txt]

if {$run} {
    reset_run synth_1
    launch_runs impl_1 -to_step write_bitstream -jobs 2
    wait_on_runs impl_1
    puts "RESULT impl_1: [get_property STATUS [get_runs impl_1]] [get_property PROGRESS [get_runs impl_1]]"
}
close_project
