"""Collects the Chromatic's own Game Boy core for Verilator. What makes the picture is left exactly as it is. Changed: parts marked
simulation-only go, save states (unused on the Chromatic) hold their reset value, and the sound unit is left out, because the game
only ever writes to it. Usage: prep.py <oss-chromatic-console-fpga> <Gameboy_MiSTer> <oss-cad-suite> <output folder>"""
import re, os, subprocess, sys
C, M, B, O = map(os.path.abspath, sys.argv[1:5]); E = C+'/esp32t/src/rtl/EMU/'; M += '/rtl/'; V = O+'/v/'; G = O+'/ghdl/'; B += '/bin/'
for d in (V+'BootROMs', G): os.makedirs(d, exist_ok=True)
rd=lambda p: open(p,encoding='latin-1').read().replace('\r\n','\n')
def strip(t): return re.sub(r'//\s*synthesis translate_off.*?//\s*synthesis translate_on','',t,flags=re.S)
for f in ('emu_system_top.v','cart.v','CORE/gb.v','CORE/video.v','CORE/videoBypass.v','CORE/sprites.v','CORE/link.v','CORE/cheatcodes.sv','CORE/dpramV.v','CORE/dpram_difV.v'):
    t=strip(rd(E+f))
    if f.endswith('dpramV.v'): assert 'dpram [2**addr_width-1:0]' in t; t=t.replace('dpram [2**addr_width-1:0]','dpram [2**addr_width-1:0] /*verilator public_flat_rd*/')
    if f.endswith('/video.v'):
        for n in ('bgpd','obpd'): t,k=re.subn(r'reg\[7:0\] %s \[63:0\][^;]*;'%n,'reg[7:0] %s [63:0] /*verilator public_flat_rd*/;'%n,t); assert k==1
        t,k=re.subn(r'reg \[7:0\] v_cnt;','reg [7:0] v_cnt /*verilator public_flat_rd*/;',t); assert k==1
    if f.endswith('gb.v'):
        for a in ('wire oam_cpu_allow;','wire vram_cpu_allow;','reg vram_bank;','wire cpu_wr_n_edge;'):
            assert t.count(a)==1,a; t=t.replace(a,a[:-1]+' /*verilator public_flat_rd*/;')
        t,k=re.subn(r'wire \[15:0\] cpu_addr;','wire [15:0] cpu_addr /*verilator public_flat_rd*/;',t); assert k == 1
        for a in ('cpu_m1_n','cpu_rd_n'):
            t,k=re.subn(r'\bwire %s\s*(;|=)'%a,r'wire %s /*verilator public_flat_rd*/ \1'%a,t); assert k == 1
    open(V+os.path.basename(f),'w').write(t)
for f in ('hdma.v','timer.v'): open(V+f,'w').write(strip(rd(M+f)))
open(V+'BootROMs/cgb_boot.mif.vmem','w').write(rd(E+'CORE/BootROMs/cgb_boot.mif.vmem'))
open(V+'stubs.v','w').write('''module audio_filter(input reset, input clk, input [15:0] core_l, input [15:0] core_r, output [15:0] filter_l, output [15:0] filter_r); assign filter_l = core_l; assign filter_r = core_r; endmodule
module eReg_SavestateV #(parameter integer index = 0, parameter integer Adr = 0, parameter integer upper = 0, parameter integer lower = 0, parameter [63:0] def = 64'd0) (input clk, input [63:0] BUS_Din, input [9:0] BUS_Adr, input BUS_wren, input BUS_rst, output [63:0] BUS_Dout, input [upper:lower] Din, output [upper:lower] Dout);
  assign Dout = def[upper:lower]; assign BUS_Dout = 64'd0; endmodule
''')
T=E+'CORE/'; files=[]
for p in (T+'bus_savestates.vhd',M+'reg_savestates.vhd',M+'T80/T80_Pack.vhd',M+'T80/T80_ALU.vhd',M+'T80/T80_Reg.vhd',T+'T80/T80_MCode.vhd',T+'T80/T80.vhd',T+'T80/GBse.vhd',T+'gbc_snd.vhd',T+'speedcontrol.vhd',M+'gb_savestates.vhd',M+'gb_statemanager.vhd'):
    t=rd(p); b=os.path.basename(p)
    if b=='T80.vhd': t,k=re.subn(r'^(\s*)alu : T80_ALU',r'\1u_alu : T80_ALU',t,flags=re.M|re.I); assert k == 1
    if b=='bus_savestates.vhd':
        t,k=re.subn(r'architecture arch of eReg_SavestateV is.*?end architecture;',"architecture arch of eReg_SavestateV is\nbegin\n   Dout     <= def(upper downto lower);\n   BUS_Dout <= (others => '0');\nend architecture;",t,count=1,flags=re.S); assert k==1
    open(G+b,'w',encoding='latin-1').write(t); files.append(G+b)
a=['--std=08','-fsynopsys','--workdir='+G]; subprocess.run([B+'ghdl','-a',*a,*files],check=True,stderr=subprocess.DEVNULL); mods={}
for top,g in (('GBse',{}),('gbc_snd',{}),('speedcontrol',{}),('gb_savestates',{}),('gb_statemanager',{'Softmap_SaveState_ADDR':58720256,'Softmap_Rewind_ADDR':33554432})):
    o=subprocess.run([B+'ghdl','--synth',*a,'--out=verilog',*['-g%s=%d'%kv for kv in g.items()],top],check=True,capture_output=True,text=True).stdout
    for body,name in re.findall(r'(module\s+(\S+).*?endmodule\n)',o,re.S): mods.setdefault(name,body)
    if g: mods[top]=mods[top].replace('module %s\n'%top,'module %s #(%s)\n'%(top,', '.join('parameter %s = %d'%kv for kv in g.items())),1)
m = mods['gbc_snd']; h = m[:m.index(');')+2]; assert h.count('output') == 4
mods['gbc_snd'] = h+"\n  assign s1_readdata = 8'hFF; assign snd_left = 0; assign snd_right = 0; assign SaveStateBus_Dout = 0;\nendmodule\n"
open(V+'vhdl.v','w').write(re.sub(r'\bdo\b','do_','\n'.join(mods.values())))
