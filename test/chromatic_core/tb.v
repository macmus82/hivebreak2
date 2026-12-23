// inputs go through registers, so that a clock edge costs only what it changes
module tb(input hclk, input pclk, input reset_n, input [7:0] din, input [7:0] keys);
  reg rst_r; reg [7:0] keys_r; always @(posedge hclk) begin rst_r <= reset_n; keys_r <= keys; end
  wire [15:0] A /*verilator public_flat_rd*/; wire CS /*verilator public_flat_rd*/, WR /*verilator public_flat_rd*/; wire [7:0] DO /*verilator public_flat_rd*/;
  wire clkena /*verilator public_flat_rd*/, lcdon /*verilator public_flat_rd*/; wire [14:0] data /*verilator public_flat_rd*/;
  emu_system_top e(.hclk(hclk), .pclk(pclk), .fclk(1'b0), .xclk(1'b0), .reset_n(rst_r), .POWER_GOOD(1'b1), .customPaletteEna(1'b0), .paletteBGIn(64'd0), .paletteOBJ0In(64'd0), .paletteOBJ1In(64'd0), .gbc_color_temp(3'd0), .paletteOff(1'b0),
    .gbc_mode(), .gpd(), .BTN_NODIAGONAL(1'b0), .BTN_A(keys_r[4]), .BTN_B(keys_r[5]), .BTN_DPAD_DOWN(keys_r[3]), .BTN_DPAD_LEFT(keys_r[1]), .BTN_DPAD_RIGHT(keys_r[0]), .BTN_DPAD_UP(keys_r[2]), .BTN_MENU(1'b0), .BTN_SEL(keys_r[6]), .BTN_START(keys_r[7]), .MENU_CLOSED(1'b1),
    .boot_rom_enabled(), .CART_A(A), .CART_CLK(), .CART_CS(CS), .CART_D_IN(din), .CART_D_OUT(DO), .CART_RD(), .CART_WR(WR), .CART_DATA_DIR_E(), .IR_RX(1'b1), .IR_LED(), .LINK_CLK(), .LINK_CLK_DIR_LV(), .LINK_IN(1'b1), .LINK_OUT(), .left(), .right(), .lcd_on_int(lcdon), .lcd_off_overwrite(),
    .LCD_INIT_DONE(1'b1), .gb_lcd_clkena(clkena), .gb_lcd_data(data), .gb_lcd_mode(), .gb_lcd_on(), .gb_lcd_vsync(), .latched_cart_rst_n(1'b1), .o_emulator_reset());
endmodule
