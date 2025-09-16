#!/usr/bin/env python

# 2023/06/01 SH Wang: add ID and keep log for BFM

import casperfpga,time,numpy,struct,sys,logging
import numpy as np
import os   # SH: path.exist;  environ
from datetime import datetime, timezone     #SH for log

inp = sys.argv[0:]
pg  = inp.pop(0)
tp  = 'pos'
#idir = 'BFM'  ##SH: assuming under rfsoc/python_zcu216
exlist = []
nAnt  = 16
nChan = 2048    # the matrix for this version (4 packets over 2048ch) need to specify all 2048ch
scale = 127
readback = False


# SH ---
BW_MHz = 400.
FreqBin_MHz = 800./ nChan
#flim  = [400., 800.]
freq0 = 400.

bfmID = ''  
strLog = ''
BFMDir='/home/BURSTT_Ogasawara/rfsoc/python_zcu216/BFM' 
BFMLogDir='/home/BURSTT_Ogasawara/burstt-log/fpga'

idir = BFMDir

#---

usage = '''
write the selected BFM to FPGA
files are loaded from BFM/ folder
syntax:
    %s <FPGA_IP> <FPGA_ID> [options]

    e.g. 192.168.40.223 0

    <FPGA_IP>: 192.168.40.*
    <FPGA_ID>: {0,1,2,3}

options are:
    -t type         # pos: 16-beams beamform
                    # idt: 16-ant, bandpass EQ
                    # vis: for 4-ant visibility
                    # (default: %s)

    -s scale        # BFM was normalized to max=4096
                    # FPGA expects max=127
                    # set the conversion: *(scale/4096)
                    # (default: %d)

    --exclude '...' # exclude certain antennas from beamforming
                    # give a quoted list of antenna ids, separated by space
                    # e.g. --exclude '0 1 2 3'

    -v              # enable reading back the parameters

    -b <BFM_ID>     # unique ID for beamforming matrix. must match with existing files. e.g. "bf16-20240519" for loading "fpga*-bf16-20240519.{idt,pos,vis}.npy"

    --freq0         # set the min frequency in MHz (default: %.1f MHz)

''' % (pg, tp, scale, freq0)


#--flim fmin fmax    # set the spectrum min/max freq in MHz
#                    # (default: [%.1f, %.1f] MHz )

if (len(inp) < 2):
#if (len(inp) < 3):  # SH: +bfmID
    sys.exit(usage)

while (inp):
    k = inp.pop(0)
    if (k == '-t'):
        tp = inp.pop(0)
    elif (k == '-s'):
        scale = int(inp.pop(0))
    elif (k == '--exclude'):
        tmp = inp.pop(0)
        exlist = [int(x) for x in tmp.split()]
    elif (k == '-v'):
        readback = True
    elif (k == '-b'):   #SH
        bfmID = inp.pop(0)
    elif (k == '--freq0'): # SH 2024/10/03 added
        freq0 = float(inp.pop(0))
        print(f'\t freq0 = %.3f MHz'%(freq0) )
    #elif (k == '--flim'): # SH 2024/10/03 added
    #    flim[0] = float(inp.pop(0))
    #    flim[1] = float(inp.pop(0))

    elif (k.startswith('-')):
        sys.exit('unknown option: %s'%k)
    else:
        ip = k
        fpga_id = int(inp.pop(0))
        print(f'\t--> FPGA ID: %d  IP: %s'%(fpga_id, ip))


#ip = '192.168.40.223'   # FPGA0
fpga = casperfpga.CasperFpga(ip)
fpga.get_system_information()

fpga_name = 'fpga%d'%fpga_id

# SH -------------
# rsplit( delimiter, maxsplit) to get substring
indexFPGA = ip.rsplit('.',1)[-1]
#BFMLogName= '{}/bfm-fpga{}.log'.format(BFMLogDir, indexFPGA )

#HostName= os.environ['HOSTNAME']    #burstt#
#BFMLogName= '{}/bfm-{}-fpga{}.log'.format(BFMLogDir, HostName, indexFPGA )

# HostName not working for main station with servers and 16 FPGAs connecting to switch
BFMLogName= '{}/bfm-fpga{}.log'.format(BFMLogDir, indexFPGA )


#fbfm = '%s/%s.%s.npy' % (idir, fpga_name, tp)

if bfmID == '':
    print('Warning: bfmID is not specified (please use -b option)')

idir_abs = os.path.abspath(idir)  
fbfm = '%s/%s/%s.%s.npy' % (idir_abs, bfmID, fpga_name, tp)   # SH: beamforming matrix file with unique ID

# check if files exist
if os.path.exists(fbfm):
    print(f'Loading [{fbfm}]...')
else:
    print(f'Error: {fbfm} not exist. Skip loading.')
    sys.exit()

#SH: for log
#timestamp_iso_start = datetime.utcnow().isoformat()
timestamp_iso_start = datetime.now(timezone.utc).isoformat()
strLog = timestamp_iso_start + '\t' + ip + '\t' + fbfm
# -----------

if (tp == 'pos'):
    scale *= 1
else:
    scale *= 3

# SH: no freq range info
BFM = np.load(fbfm)
## BFM.shape = (nBeams, nAnt, nChan, 2)

# === SH

print('BFM shape: ', BFM.shape)
nChan_bfm = BFM.shape[2]

N_not0 = np.count_nonzero(BFM[:,:,:,0])  # SH: debug
print('N nonzero elements: ', N_not0)
BFM_sub = BFM[:16, :16,0,0]
print('1st 16x16 of real part of  BFM:')
print( BFM_sub)

flim = [ freq0, freq0 + BW_MHz ]
chlim = [ int( x/FreqBin_MHz ) for x in flim ]  # floor
# *2 for complex #
index_lim = [ int(x * 2) for x in chlim ]

nChan_f = chlim[1] - chlim[0]

# consistency check
print('number of channels: %d (400 MHz BW) vs %d (BFM)'%( nChan_f, nChan_bfm) )  
if (nChan_f != nChan_bfm) :
    sys.exit('Error: channel number inconsistent with 400 MHz bandwidth.')


print('set BFM between [%.3f, %.3f] MHz = channel [%d, %d] -> index [%d, %d]...'%(flim[0], flim[1], chlim[0], chlim[1], index_lim[0], index_lim[1]))

# ===

## flagging antennas
ant_flag = []
for ai in range(nAnt):
    if ai in ant_flag:
        BFM[:,ai] = 0

## flip the order before sending to the FPGA
BFM = np.flip(BFM, axis=1) * float(scale/4096)
BFM[BFM>127] = 127
BFM[BFM<-128] = -128



## to enable, flat equalization
eq_interleave = np.zeros(nChan*2, dtype=int)
eq_interleave[0::2] = 1
eq_interleave*=16
# add a gain slope
#slope = -20.  # dB
slope = 0.  # dB
gdB  = np.arange(nChan*2, dtype=float)/(nChan*2)*slope
gain = 10.**(gdB/20.)
eq_interleave = (eq_interleave * gain).astype(int)

buf = struct.pack('>%db'%(nChan*2), *eq_interleave)

## to disable
eq0 = np.zeros(nChan*2, dtype=int)
buf0 = struct.pack('>%db'%(nChan*2), *eq0)

t0 = time.time()
t_reset = 0.    #SH

## default eq are zeros
reset = True
if (reset):
    print('resetting matrix ...')
    for ai in range(nAnt):
        for bm in range(nAnt):
            eq_name = 'bf16_%d_q%d_eq' % (ai,bm)
            fpga.blindwrite(eq_name, buf0, 0)   # disable

            #tmp = fpga.read(eq_name, 4)
            #arr = struct.unpack('>4b', tmp)
            #print(eq_name, arr)
    print('all parameters reset ...')

    t_reset = time.time() - t0  #SH
    print('elapsed:', t_reset, 'sec')

print('loading the BFM ...')
#for ai in [0]:
t1 = time.time()

for ai in range(nAnt):
    if (ai in exlist):
        continue

    for bm in range(nAnt):
        eq_name = 'bf16_%d_q%d_eq' % (ai,bm)
        ## try swapping the two axes
        #eq_name = 'bf16_%d_q%d_eq' % (bm,ai)

        # SH: original ver: writing complex BFM for ch 1024-2047  for  400-800 MHz
        #eq_interleave[2048::2] = BFM[bm,ai,:,0]
        #eq_interleave[2049::2] = BFM[bm,ai,:,1]

        # SH: new ver with variable range, write nChan_BFM (=1024 ch)
        eq_interleave[index_lim[0]  :index_lim[1]  :2] = BFM[bm,ai,:,0]
        eq_interleave[index_lim[0]+1:index_lim[1]+1:2] = BFM[bm,ai,:,1]
        # convert to 2*nChan big-Endian binary for FPGA
        buf = struct.pack('>%db'%(nChan*2), *eq_interleave)
        fpga.blindwrite(eq_name, buf, 0)            # enable

        if (readback):
            ## all channels are the same, read the first (minimal) 4 bytes (2 channels) back
            tmp = fpga.read(eq_name, 4096)
            arr = struct.unpack('>4b', tmp[2048:2052])
            print(eq_name, arr)

t_load  = time.time() - t1
print('elapsed:', t_load, 'sec')

t_elapsed = t_reset + t_load

print('total elapsed time: ', t_elapsed, 'sec')

#timestamp_iso_end = datetime.utcnow().isoformat()
timestamp_iso_end = datetime.now(timezone.utc).isoformat()
print('end time: ', timestamp_iso_end)

strLog += '\t%.3f\n'%(t_elapsed)
print( f'add entry to log [{BFMLogName}]: ', strLog)
BFMLogFile = open( BFMLogName, "a" )
BFMLogFile.write( strLog )
BFMLogFile.close()


