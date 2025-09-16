#!/usr/bin/env python

import sys, os.path, time
from subprocess import call

import resetFPGACounters  # SH: ~/shwang/script

## server-specific
#fpga_list   = [249, 246, 245, 232]  # burstt5
fpga_list   = [249, 246, 245, 220]  # burstt5 2024/07/10~ 
fpga_ids    = [0, 1, 2, 3]



## general
bc_reload   = True      # reload the bitcode or not
quickclock  = False     # reset clock or not
bc_type     = '16bit'   # type of bitcode to load
                        # exact version defined in the config files
# BFM
writeBFM    = False
## for beamform bitcode only
tp = 'pos'
# pos: 16-beams beamform
# idt: 16-ant, bandpass EQ
# vis: for 4-ant visibility

bfmID = ''    #SH: unique ID

# SH: for low-freq mode only
flim = [400., 800.]
nChan = 2048
FreqBin = 800./ nChan
freq0 = 400.    # MHz
BW_MHz  = 400.
set_start_ch = False    # starting frequency channel



inp = sys.argv[0:]
pg  = inp.pop(0)

# SH: 2024/09/10 add '300m' and 'bf16_300m' 'bf64_300m' option 
usage   = '''
a tool to help reload multiple FPGAs

syntax:
    %s <bc_type> [options]

    <bc_type> is one of:
    16bit   --> 16-bit, no-beamform, for calibration
    bf16    --> 16-ant beamform, single destination
    bf64    --> 16-ant beamform, multiple destinations

    300m    --> 16-bit, no-beamform, 300-700 MHz
    bf16_300m --> 16-ant beamform, arbituary start frequency with  400 MHz bandwidth; single destination
    bf64_300m --> 16-ant beamform, arbituary start frequency with  400 MHz bandwidth; multiple destinations
options are:
-t <tp>             # specify the type of BFM to write
                    # (default) 'pos': normal beamform
                    # 'idt': identity matrix, beam = antenna
                    # 'vis': special mode for saving visibility using intensity streams
--no-reload         # do not reload bitcode, useful for writing BFM only
                    # (default: will reload)
--quickclock        # reset clock PLL while reloading the bitcode
                    # (default: do not reset PLL)

--bfmid             # (test by SH) specify the unique ID of BFM, e.g. 'bf16-240519' for loading 'fpga*-bf16-240519.{idt,pos,vis}.npy'
--freq0 fmin        # set the spectrum min freq in MHz
                    # (default: %.1f MHz )


''' % (pg,freq0)


if (len(inp)<1):
    sys.exit(usage)

while (inp):
    k = inp.pop(0)
    if (k == '-t'):
        tp = inp.pop(0)
    elif (k == '--no-reload'):
        bc_reload = False
    elif (k == '--quickclock'):
        quickclock = True
    elif (k == '--bfmid'): #SH
        bfmID = inp.pop(0)
    elif (k == '--freq0'): # SH
        freq0 = float(inp.pop(0))
    #elif (k == '--flim'): # SH
    #    flim[0] = float(inp.pop(0))
    #    flim[1] = float(inp.pop(0)
    elif (k.startswith('-')):
        sys.exit('unknown option: %s'%k)
    else:
        bc_type = k
        print('get bitcode type: [%s] length %d'%( repr(bc_type), len(bc_type))) #SH: debug

if (bc_type == '16bit'):
    cname = '16bit_mts.config'
elif (bc_type == '300m'):
    cname = '16bit_300m.config'
    freq0 = 300. # SH: overwrite
elif (bc_type == 'bf16'):
    cname = 'bf16.config'
    writeBFM = True
elif (bc_type == 'bf64'):
    cname = 'bf64.config'
    writeBFM = True
# SH 2024/09/10
elif (bc_type == 'bf16_300m'):
    cname = 'bf16_300m.config'
    writeBFM = True
    set_start_ch = True
    freq0 = 300. # SH: overwrite
elif (bc_type == 'bf64_300m'):
    cname = 'bf64_300m.config'
    writeBFM = True
    set_start_ch = True
    freq0 = 300. # SH: overwrite
else:
    print(bc_type)
    sys.exit('unknown bitcode config: %s'%bc_type)

cdir = 'fpga_configs/nantou'

nFPGA = len(fpga_list)


for i in range(nFPGA):
    fpga = fpga_list[i]
    ip = '192.168.40.%d'%fpga
    conf = '%s/fpga%d_%s'%(cdir,fpga,cname)
    fpgaid = fpga_ids[i]

    #cmd0 = 'python zcu216_100g_config.py -c %s %s'%(conf, ip)
    cmd0 = 'python zcu216_100g_config_log.py -c %s %s'%(conf, ip)   #SH: test with log
    if (quickclock):
        cmd = cmd0 + ' --quickclock'
    else:
        cmd = cmd0

    if (bc_reload):
        print(cmd)
        call(cmd, shell=True)

    # SH: bfmID must be given, otherwise it gets error
    if writeBFM :
        if (len(bfmID) == 0 ):
            print('**** Warning: BFM not given. Skip writing')
        else:
            #cmd1 = 'python zcu216_bf16_writeBFM.py %s %d -t %s' % (ip, fpgaid, tp)
            #SH: zcu216_bf16_writeBFM_log.py  <FPGA_IP> <FPGA_ID> <BFM_ID> [options]
            # FPGA IP and ID must be given in pair
            cmd1 = 'python zcu216_bf16_writeBFM_log.py %s %d -b %s -t %s --freq0 %.1f' % (ip, fpgaid, bfmID,  tp, freq0 ) #SH: test with log and IDl; this assumes under rfsoc/python_zcu216 folder
            print(cmd1)
            call(cmd1, shell=True)


# SH: 
# set variable freq range
if set_start_ch:

    # freq to ch #
    #start_ch = np.floor(freq0 / FreqBin)
    
    start_ch = int( freq0 / FreqBin ) // 2  #take floor   e.g. 300 MHz -> 768 -> 384 
    #start_ch = 383  # 2024/10/28  temporary for current bitcode, which has freq offset and swap (Kyle)
    print('start freq : %.1f MHz -> start_ch = %d'%(freq0, start_ch))

    import setFPGA

    # use list for sys.argv
    args = ['-f', '%d'%(start_ch)]
    # use default FPGA list
    setFPGA.setFPGA(args)

# reset FPGA counters
if (bc_reload):
    print('reset FPGA counters...')
    #args = ['LTN', '4']
    # new ver using IP list
    args = ['4']
    resetFPGACounters.main( args )

# set starting freq ch for bf{16,64}_x2
