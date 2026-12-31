set script_dir [file dirname [file normalize [info script]]]
set repo_root [file normalize [file join $script_dir ../..]]
set project_dir [file join $repo_root target gowin APEX_F_v0_2_0_Console138K_B]

create_project -name APEX_F_v0_2_0 \
    -dir $project_dir \
    -pn GW5AST-LV138PG484AC1/I0 \
    -device_version B \
    -force

set_option -top_module apex_f_Top
set_option -global_freq 50
set_option -verilog_std sysv2017

set ram [file join $project_dir dpb.sv]
set image [file join $repo_root tests build coremark.ram.hex]
if {![file exists $image]} { error "Run make coremark first" }
exec python3 [file join $script_dir dpb.py] $image > $ram
add_file $ram
foreach source [glob [file join $repo_root target *.sv]] {
    if {[file tail $source] ne "memory.sv"} { add_file $source }
}
add_file [file join $script_dir apex_f_50mhz.sdc]

run all

puts "APEX_F Gowin synth and PnR finished for GW5AST-138B with a 20 ns constraint."
