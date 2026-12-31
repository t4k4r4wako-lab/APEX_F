module tb_boot;
`ifdef GATE
    GSR GSR(.GSRI(1'b1));
`endif
    logic clk = 0, rst = 0;
    wire halted, retired, stall, flush;
    apex_f_Top
`ifndef GATE
        #(.RAM_INIT_FILE("tests/build/coremark.ram.hex"))
`endif
    dut (
        .clk(clk), .rst(rst), .halted(halted), .uart_tx(), .uart_tx_valid(),
        .uart_tx_data(), .test_done(), .test_failed(), .test_exit_code(),
        .retired_event(retired), .stall_event(stall), .flush_event(flush)
    );
    always #30 clk = !clk;
    initial begin
        repeat (5) @(negedge clk);
        rst = 1;
        repeat (1500) begin
            @(negedge clk);
            if (halted !== 0) $fatal(1, "Unexpected halt");
            $display("%b%b%b", retired, stall, flush);
        end
        $finish;
    end
endmodule
