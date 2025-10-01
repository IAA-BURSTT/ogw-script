#!/usr/bin/env python

import sys, os.path, time
from subprocess import call
from glob import glob

from fpga_alias import *


## server-specific

#cdir = 'fpga_configs/fushan_sw'
cdir = 'fpga_configs/ogasawara'

## general
bc_reload   = True      # reload the bitcode or not
quickclock  = False     # reset clock or not
setclock    = False     # another method for clock PLL
bc_type     = '16bit'   # type of bitcode to load
                        # exact version defined in the config files
bdir        = None

writeBFM    = False
## for beamform bitcode only
tp = 'pos'
# pos: 16-beams beamform
# idt: 16-ant, bandpass EQ
# vis: for 4-ant visibility

#beam0 = -7.5    # default value for beam offset (pos)
beam0 = -3.5    # default value for beam offset (pos)
op = ''

IPPrefix='133.40.44.'

inp = sys.argv[0:]
pg  = inp.pop(0)

usage   = '''
a tool to help reload multiple FPGAs

syntax:
    %s [--bc <bc_type>] -b <bdir> <list of FPGA_IDs> [options]

    <FPGA_IDs> are 223, 224, 222, 229, ... etc.
    (i.e. xxx as in %sxxx)

options are:
-c <cdir>           # <cdir> is the main directory of the fpga configs (common and board)
                    # (default: %s)
-B <bdir>           # <bdir> is the subfolder (in %s)
                    # that contains the specific FPGA board settings
                    # (default: None)
                    # can not be omitted!
--bc <bc_type>      # specify the bitcode type, one of:
                    #   16bit   --> 16-bit, no-beamform, for calibration
                    #   bf16    --> 16-ant beamform, single destination
                    #   bf64    --> 16-ant beamform, multiple destinations
                    #   np      --> no packet (bf16 with sel400=0)
                    # (default: %s)
-t <tp>             # specify the type of BFM to write
                    # (default) 'pos': normal beamform
                    # 'idt': identity matrix, beam = antenna
                    # 'vis': special mode for saving visibility using intensity streams
-b <bfmID>          # the subfolder in BFM/ that contains the antCal.npy files
--beam0 <N>         # the Eastern beam off set number (default: %.1f)
--rows <ROWs>       # the corresponding rows of the FPGA_IDs specified
                    # range 1 to 16
                    # this is used to load the calibration file
                    # (default: defined in fpga_alias.py)
--no-reload         # do not reload bitcode, useful for writing BFM only
                    # (default: will reload)
--quickclock        # reset clock PLL while reloading the bitcode
                    # (default: do not reset PLL)
--setclock          # reset clock PLL while reloading the bitcode
                    # (default: do not reset PLL)

--op 'string'       # other options to be passed to zcu216_writeBFM_log.py
                    # remember to quote the options as a single string
                    # e.g. --op '--theta_off 0.5 --smooth 4'
''' % (pg, IPPrefix, cdir, cdir, bc_type, beam0)



if (len(inp)<1):
    cdir_ls = os.listdir(cdir)
    print('available sub-folder:', cdir_ls)
    sys.exit(usage)

fpga_list = []
while (inp):
    k = inp.pop(0)
    if (k == '-t'):
        tp = inp.pop(0)
    elif (k == '-c'):
        cdir = inp.pop(0)
    elif (k == '-B'):
        bdir = inp.pop(0)
    elif (k == '-b'):
        bfmID = inp.pop(0)
    elif (k == '--beam0'):
        beam0 = float(inp.pop(0))
    elif (k == '--bc'):
        bc_type = inp.pop(0)
    elif (k == '--no-reload'):
        bc_reload = False
    elif (k == '--quickclock'):
        quickclock = True
    elif (k == '--setclock'):
        setclock = True
    elif (k == '--op'):
        op = inp.pop(0)
    elif (k.startswith('-')):
        sys.exit('unknown option: %s'%k)
    else:
        fpga_list.append(k)

if (bc_type == '16bit'):
    cname = '16bit_mts.config'
elif (bc_type == 'bf16'):
    cname = 'bf16.config'
    writeBFM = True
elif (bc_type == 'bf64'):
    cname = 'bf64.config'
    writeBFM = True
elif (bc_type == 'bf256'):
    cname = 'bf256.config'
    writeBFM = True
elif (bc_type == 'np'):
    conf = 'fpga_configs/test_nopack.config'
    writeBFM = False
else:
    sys.exit('unknown bitcode config: %'%bc_type)


nFPGA = len(fpga_list)


for i in range(nFPGA):
    fpga = fpga_list[i]
    #ip = '192.168.40.%s'%fpga

    # VERA LAN IP:   FPGA 232  -> 187
    ip = '%s%s'%(IPPrefix, fpga)
    if (bc_type == 'np'):
        cmd0 = 'python zcu216_100g_config2_log.py -c %s %s'%(conf, ip)
    else:
        #conf = '%s/%s/fpga%s.config'%(cdir,bdir,fpga)

        patt = '%s/%s/*fpga%s.config'%(cdir,bdir,fpga)
        print('pattern: ', patt)
        conf = glob(patt)[0]
        if (not os.path.isfile(conf)):
            print('skip:: error finding config file:', conf)
            continue
        common = '%s/common_%s'%(cdir,cname)
        cmd0 = 'python zcu216_100g_config2_log.py -c %s -C %s %s'%(conf, common, ip)

    if (quickclock):
        cmd = cmd0 + ' --quickclock'
    elif (setclock):
        cmd = cmd0 + ' --setclock'
    else:
        cmd = cmd0

    if (bc_reload):
        print(cmd)
        call(cmd, shell=True)

    if (writeBFM):
        #cmd1 = 'python zcu216_bf16_writeBFM_log.py %s %d -t %s -b %s' % (ip, fpgaid, tp, bfmID)
        cmd1 = 'python zcu216_writeBFM_log.py %s -t %s -b %s' % (fpga, tp, bfmID)
        cmd1 += ' %s'%op
        if (tp == 'pos'):
            cmd1 = cmd1 + ' --beam0 %.1f'%beam0
        print(cmd1)
        call(cmd1, shell=True)

