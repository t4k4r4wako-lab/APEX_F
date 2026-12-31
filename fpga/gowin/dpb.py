"""Map the 64 KiB Console RAM to 32 GW5AST B dual-port blocks."""
from pathlib import Path
import sys

words = [int(line, 16) for line in Path(sys.argv[1]).read_text().splitlines()]
if not 0 < len(words) <= 8192 or any(not 0 <= w < 2**64 for w in words):
    sys.exit("Expected 1..8192 64-bit hex words")

print("""module apex_f_Memory #(parameter DEPTH=8192, parameter string INIT_FILE="") (
    input wire clk, p1_ren, p2_ren, p2_wen,
    input wire [63:0] p1_addr, p2_addr, p2_wdata,
    input wire [7:0] p2_wmask,
    output wire [63:0] p1_rdata, p2_rdata
);""")
for block in range(32):
    bit = 2 * block
    print(f"""wire [15:0] a{block}, b{block};
assign p1_rdata[{bit} +: 2] = a{block}[1:0];
assign p2_rdata[{bit} +: 2] = b{block}[1:0];
wire wr{block} = p2_wen && p2_wmask[{bit // 8}];
DPB #(
    .BIT_WIDTH_0(2), .BIT_WIDTH_1(2),
    .READ_MODE0(1'b0), .READ_MODE1(1'b0),
    .WRITE_MODE0(2'b00), .WRITE_MODE1(2'b00)""", end="")
    for start in range(0, len(words), 128):
        chunk = words[start:start + 128]
        value = sum(((word >> bit) & 3) << (2*i) for i, word in enumerate(chunk))
        if value:
            print(f",\n    .INIT_RAM_{start // 128:02X}(256'h{value:064x})", end="")
    print(f"""
) ram{block} (
    .CLKA(clk), .CLKB(clk), .OCEA(1'b0), .OCEB(1'b0),
    .RESETA(1'b0), .RESETB(1'b0), .BLKSELA(3'b0), .BLKSELB(3'b0),
    .CEA(p1_ren), .CEB((p2_ren && !p2_wen) || wr{block}),
    .WREA(1'b0), .WREB(wr{block}),
    .ADA({{p1_addr[15:3],1'b0}}), .ADB({{p2_addr[15:3],1'b0}}),
    .DIA(16'b0), .DIB({{14'b0,p2_wdata[{bit} +: 2]}}),
    .DOA(a{block}), .DOB(b{block})
);""")
print("endmodule")
