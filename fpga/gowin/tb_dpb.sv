module tb_dpb;
    GSR GSR(.GSRI(1'b1));
    logic clk=0, p1_ren=1, p2_ren=1, p2_wen=0;
    logic [63:0] p1_addr=0, p2_addr=8, p2_wdata=64'h0123456789abcdef;
    logic [7:0] p2_wmask=0;
    wire [63:0] p1_rdata, p2_rdata;
    logic [63:0] image [0:8191];
    apex_f_Memory dut(.*);
    task tick;
        #10 clk=1;
        #10 clk=0;
    endtask
    initial begin
        $readmemh("tests/build/coremark.ram.hex",image);
        for (integer i=0; i<8192; i++) begin
            p1_addr=i*8;
            p2_addr=(8191-i)*8;
            tick();
            if (!$isunknown(image[i]) && p1_rdata !== image[i]) $fatal(1,"port A %d",i);
            if (!$isunknown(image[8191-i]) && p2_rdata !== image[8191-i]) $fatal(1,"port B %d",i);
        end
        p1_ren=0;
        for (integer j=0; j<8; j++) begin
            p2_wen=1;
            p2_wmask=1<<j;
            tick();
            if (p2_rdata !== image[0]) $fatal(1,"hold");
            image[0][8*j+:8]=p2_wdata[8*j+:8];
            p2_wen=0;
            tick();
            if (p2_rdata !== image[0]) $fatal(1,"mask %d",j);
        end
        $display("DPB PASS");
        $finish;
    end
endmodule
