#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
project=target/gowin/APEX_F_v0_2_0_Console138K_B
lib=${GOWIN_SIMLIB:-$HOME/tools/gowin/IDE/simlib/gw5a/prim_sim.v}
out="$project/check"
mkdir -p "$out"
iverilog -g2012 -s tb_dpb -o "$out/dpb" fpga/gowin/tb_dpb.sv "$project/dpb.sv" "$lib"
vvp "$out/dpb"
iverilog -g2012 -DGATE -s tb_boot -o "$out/gate" fpga/gowin/tb_boot.sv \
    "$project/APEX_F_v0_2_0/impl/gwsynthesis/APEX_F_v0_2_0.vg" "$lib"
vvp "$out/gate" > "$out/gate.log"
verilator --binary --timing -j 4 --top-module tb_boot --Mdir "$out/rtl" \
    target/{core_config,types,corectrl,isa,memory_map,alu,branch_unit,decoder,immediate_generator,register_file,load_store_unit,core,bus_controller,mask_rom,memory,uart16550,test_finisher,top}.sv \
    fpga/gowin/tb_boot.sv
"$out/rtl/Vtb_boot" > "$out/rtl.log"
for model in rtl gate; do
    grep -E '^[01]{3}$' "$out/$model.log" > "$out/$model.trace"
    test "$(wc -l < "$out/$model.trace")" = 1500
done
diff -u "$out/rtl.trace" "$out/gate.trace"
