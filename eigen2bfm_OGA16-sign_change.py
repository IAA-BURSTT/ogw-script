#!/usr/bin/env python

# Latest update : (Hiroto, 2025/09/12) Defined nBeam=nBeam_EW*nBeam_NS as the total beam number.

import matplotlib
matplotlib.use('agg')
import matplotlib.pyplot as plt
from glob import glob
import time

from packet_func import *
from loadh5 import *

t0 = time.time()

nAnt_EW  = 8   # E-W
nAnt_NS  = 2   # N-S
nAnt     = 16  # total
nBeam_EW = 8  # E-W beams
nBeam_NS = 2  # N-S beams
nBeam    = nBeam_EW * nBeam_NS # the total beam number
nChan    = 1024
flim     = [400., 800.]
lamb0    = 2.998e8/400e6   # longest wavelength
sep_EW   = 1.    # meters
sep_NS   = 1.    # meters
#aconf = 'FUSHAN6_230418.config'
#aconf    = '1m'    # the default 1m spacing 1D array
aconf    = './ogasawara_8x2_simple.config'    # 8x2 OGW-16 antenna array with 1m spacing; This option is ignored; use pos_EW, pos_NS instead

theta_man_EW = None
theta_man_NS = None

ant_flag = []
## antenna selection for visibility
asel     = [0, 2, 9, 15] # bl: 2, 6, 7, 9, 13, 15
#asel = [0, 1, 4, 15] # bl: 1, 3, 4, 11, 14, 15
beam0_EW = -3.5     # offset toward East
beam0_NS = 0      # offset toward North
#theta_rot = -5.5   # OGA16 has an angular offset by -5.5 deg compared to the true North.
#feig = 'fpga0.1214114800.bin.eigen.h5'
theta_off = 0.
use_coeff = False
fpga_id  = -1


# initialize explicitly
pos_EW = np.arange(0., nAnt_EW * sep_EW, sep_EW)
pos_NS = np.arange(0., nAnt_NS * sep_NS, sep_NS)



inp = sys.argv[0:]
pg  = inp.pop(0)

usage = '''
derive beamform parameters from preprocssed eigenmodes
multiple files can be given, each will be processed independently

syntax:
    %s <eigen.h5_file> <FPGA_ID> [options]

    FPGA_ID:    0, 1, 2, 3

    options are:
    --coeff             # use the coeff normalized eigenmodes
                        # default: bandpass normalized eigenmodes
    --flag '...'        # antenna numbers to mask (0--15)
                        # quote multiple numbers with blank separation
    --aconf ACONF       # specify an antenna configuration file
                        # default: 1m spacing E-W array
    --off theta_off     # additional offset angle of the beams in deg
                        # default: %.2f deg
    --beam0 B0          # specify the offset of the beams along E-W
                        # 0 puts the East-most beam at zenith
                        # -3.5 puts equal number of beams to the West and East
                        # -8 shifts all the beams to the East
                        #   (including the last West-most beam)
                        # default: %.1f
    --vis_sel '....'    # specify the 4 antenna numbers used for visibility
                        # default: [%s]
    --theta_NS 'angles'
                    # manually specify the angular offset (in deg) for N-S beams
                    # quote the strings and separate by space
                    # will override beam0 setting
(arguments for specific angles along N-S to be added)
''' % (pg, theta_off, beam0_EW, ', '.join(map(str,asel)))

if (len(inp)<2):
    sys.exit(usage)

files = []
while (inp):
    k = inp.pop(0)
    if (k == '--flag'):
        tmp = inp.pop(0)
        ant_flag = [int(x) for x in tmp.split()]
    elif (k == '--coeff'):
        use_coeff = True
    elif (k == '--off'):
        theta_off = float(inp.pop(0))
    elif (k == '--beam0'):
        beam0_EW = float(inp.pop(0))
    elif (k == '--theta_NS'):
        tmp = inp.pop(0).split()
        theta_man_NS = [float(x) for x in tmp]
    elif (k == '--aconf'):
        aconf = inp.pop(0)
    elif (k == '--vis_sel'):
        tmp = inp.pop(0)
        asel = [int(x) for x in tmp.split()]
        if (len(asel) != 4):
            sys.exit('error getting the vis_sel: %s'%tmp)
    elif (k.startswith('-')):
        sys.exit('unknown option: %s'%k)
    else:
        files.append(k)
        fpga_id = int(inp.pop(0))

if (fpga_id < 0 or fpga_id > 3):
    sys.exit('fpga_id should be 0, 1, 2, or 3')

nFile = len(files)
print('nFile:', nFile, 'files:', files)

cwd = os.getcwd()

y = np.arange(nAnt)
ch = np.arange(nChan)
CC, YY = np.meshgrid(ch, y)

# loading antenna positions
# if (aconf == '1m'):
#     sep = 1
#     pos = np.arange(nAnt)
# else:
#     if (not os.path.isfile(aconf)):
#         sys.exit('error finding the antenna config file:', aconf)
#     pos = np.loadtxt(aconf, usecols=(1,))
#     sep = np.median(pos[1:]-pos[:-1])
# print('sep (m):', sep, 'pos (m):', pos)

# define wavelengths
fMHz = np.linspace(flim[0], flim[1], nChan, endpoint=False)  # in MHz
lamb = 2.998e8 / (fMHz * 1e6)  # in meters
#print('wavelengths in m:', lamb)

# E-W delay
sin_theta_m_EW = lamb0 / sep_EW / nAnt_EW * (np.arange(nAnt_EW) + beam0_EW)  # offset toward East (HA<0)
theta_deg_EW = np.arcsin(sin_theta_m_EW) / np.pi * 180.  # 東西方向仰角（度）
theta_deg_EW += theta_off  # オフセット角度を加える
sin_theta_m_EW = np.sin(theta_deg_EW/180.*np.pi)
print("zenith angles along E-W (theta_deg_EW) : ", theta_deg_EW)

# N-S delay
if (theta_man_NS is not None):
    theta_deg_NS = np.array(theta_man_NS)
    sin_theta_m_NS = np.sin(theta_deg_NS/180.*np.pi)

else:
    sin_theta_m_NS = lamb0 / sep_NS / nAnt_NS * (np.arange(nAnt_NS) + beam0_NS)  # 南方向へのオフセット
    theta_deg_NS = np.arcsin(sin_theta_m_NS) / np.pi * 180.  # 南北方向仰角（度）
    theta_deg_NS += theta_off  # オフセット角度を加える

    sin_theta_m_NS = np.sin(theta_deg_NS/180.*np.pi)

print("zenith angles along N-S (theta_deg_NS) : ", theta_deg_NS)

# E-W beamforming

# original ver: + sign ; must be consistent with python_zcu216/zcu216_writeBFM_log.py
#BFM_EW = np.exp(+2.j * np.pi * pos_EW.reshape((1, nAnt_EW, 1)) / lamb.reshape((1, 1, nChan)) * sin_theta_m_EW.reshape((nBeam_EW, 1, 1)))

##### SH: negative sign for consistency with simulation and  /data/rfsoc/python_zcu216/zcu216_writeBFM_log.py
### but the resulting beam ID is reverse:  beam 0 at East and beam 15 at West
BFM_EW = np.exp(-2.j * np.pi * pos_EW.reshape((1, nAnt_EW, 1)) / lamb.reshape((1, 1, nChan)) * sin_theta_m_EW.reshape((nBeam_EW, 1, 1)))

# changed to - sign for consistency with simulation and latest BFM scripts
#BFM_EW = np.exp(-2.j * np.pi * pos_EW.reshape((1, nAnt_EW, 1)) / lamb.reshape((1, 1, nChan)) * sin_theta_m_EW.reshape((nBeam_EW, 1, 1)))    # 8x8


# construct the array by repeating
BFM_EW = np.tile(BFM_EW, (2, 2, 1))
print("BFM_EW shape : (nBeam, nAnt, nChan) = ", BFM_EW.shape)

# N-S beamforming
#BFM_NS = np.exp(+2.j * np.pi * pos_NS.reshape((1, nAnt_NS, 1)) / lamb.reshape((1, 1, nChan)) * sin_theta_m_NS.reshape((nBeam_NS, 1, 1)))

##### 2025  SH: negative sign for consistency with simulation and  /data/rfsoc/python_zcu216/zcu216_writeBFM_log.py
BFM_NS = np.exp(-2.j * np.pi * pos_NS.reshape((1, nAnt_NS, 1)) / lamb.reshape((1, 1, nChan)) * sin_theta_m_NS.reshape((nBeam_NS, 1, 1)))     # 2x2



BFM_NS = np.repeat(BFM_NS, 8, axis=0)  # repeat in a row-direction
BFM_NS = np.repeat(BFM_NS, 8, axis=1)  # repeat in a line-direction
print("BFM_NS shape : (nBeam, nAnt, nChan) = ", BFM_NS.shape)

# 8x2 beamforming
BFM0 = BFM_EW * BFM_NS
print("BFM0 shape : (nBeam, nAnt, nChan) = ", BFM0.shape)


# delay correction term
#TauCorr = np.exp(-2.j*np.pi*antTau.reshape((1,nAnt,1))*fMHz.reshape((1,1,nChan))*1e-3)

## identity matrix, for antenna voltages in 4bit with calibration and EQ
IDT = np.zeros((nBeam,nAnt,nChan), dtype=complex)
for ai in range(nAnt):
    IDT[ai,ai,:] = 1+0j


for i in range(nFile):
    feig = files[i]
    print('processing:', feig)

    # loading the phase correction
    winSec = getData(feig, 'winSec')
    # eigenvectors from the scaled mode
    if (use_coeff):
        V2  = getData(feig, 'V3_coeff') # shape: (nChan, nAnt, nMode)
        odir = '%s.coeff.out' % feig
    else:
        V2  = getData(feig, 'V2_scale') # shape: (nChan, nAnt, nMode)
        odir = '%s.scale.out' % feig
    if (not os.path.isdir(odir)):
        call('mkdir %s'%odir, shell=True)

    ofile = '%s/fpga%d.info.txt' % (odir, fpga_id)
    FO = open(ofile, 'w')

    print('cwd =', cwd, file=FO)
    print('odir =', odir, file=FO)
    print('beam0_EW =', beam0_EW, file=FO)
    print('beam0_NS =', beam0_NS, file=FO)
    print('ant_flag =', ant_flag, file=FO)
    print('ant_sel =', asel, file=FO)

    # bandpass normalization for the scaled mode
    # coeff mode use the same normalization
    N2  = getData(feig, 'N2_scale') # shape: (nAnt, nChan)
    N2.mask[N2==0] = True
    for ai in ant_flag:
        N2.mask[ai] = True
    # take the leading eigenmode corresponding to the calibrator (at transit time)
    refV2  = V2[:,:,-1]         # averaged window, last mode
    refV2 /= np.abs(refV2)      # keep only the phase info
    refV2 /= refV2[:,0].reshape((-1,1)) # remove Ant0 phase
    print('refV2.shape:', refV2.shape)




    ## new phase correction term
    TauCorr = refV2.T.reshape((1,nAnt,nChan))

    #original
    #BFM1 = BFM0 * TauCorr  # pos phase correction

    ### SH: copied from /data/rfsoc/python_zcu216/zcu216_writeBFM_log.py
    BFM1 = np.flip(BFM0,axis=0) * TauCorr

    #BFM2 = BFM0 * TauCorr.conjugate()
    # BFM.shape = (nBeam, nAnt, nChan)

    IDT *= TauCorr  # positive correction

    ## intensity for visibility
    nsel = len(asel)
    VIS = np.zeros((nBeam,nAnt,nChan), dtype=complex)
    for ii in range(nsel):
        ai = asel[ii]
        VIS[ii,ai] = 1+0j
        VIS[ii,ai] *= TauCorr[0,ai]

    b = -1
    for ii in range(nsel-1):
        ai = asel[ii]
        for jj in range(ii+1,nsel):
            aj = asel[jj]
            b += 1      # bl number
            r = 4+b*2   # row (beam) number
            VIS[r,ai] = 1+0j
            VIS[r,aj] = 1+0j
            VIS[r+1,ai] = 1+0j
            VIS[r+1,aj] = 0+1j
            VIS[r,ai]   *= TauCorr[0,ai]
            VIS[r+1,ai] *= TauCorr[0,ai]
            VIS[r,aj]   *= TauCorr[0,aj]
            VIS[r+1,aj] *= TauCorr[0,aj]


    t1 = time.time()
    print('BFMs done', ' elapsed:%.1fsec'%(t1-t0))


    # bandpass equalization
    print('debug: N2 min/max', N2.min(), N2.max(), np.ma.median(N2, axis=1))
    #N2 = np.ma.median(N2, axis=1, keepdims=True)
    BEQ = 1./N2     # shape: (nAnt, nChan)
    #BEQ /= np.ma.abs(BEQ).max()
    print('debug: BEQ.max', BEQ.max())
    BEQ /= BEQ.max()
    BEQ *= 4096
    #BEQ.fill_Value = 0.
    #BEQ = BEQ.filled()
    BEQ[BEQ.mask] = 0.
    BEQ[BEQ>4096] = 4096
    print('debug: BEQ min/max', BEQ.min(), BEQ.max())
    print('debug: norm BEQ min/max', BEQ.min()/4096*127, BEQ.max()/4096*127)
    print('debug: norm BEQ median', np.ma.median(BEQ)/4096*127)
    print('BEQ min,max =', BEQ.min(), BEQ.max(), file=FO)
    print('norm BEQ min,max,med =', BEQ.min()/4096*127, BEQ.max()/4096*127, np.ma.median(BEQ)/4096*127, file=FO)

    ## override BEQ, no equalization
    #BEQ = np.ones((nAnt, nChan), dtype=float)*127

    FO.close()

    #allBFM = [BFM0, BFM1, BFM2]     # phase-only beamform matrix
    #allTYP = ['raw', 'pos', 'neg']
    allBFM = [BFM1, VIS, IDT]     # phase-only beamform matrix
    allTYP = ['pos', 'vis', 'idt']
    nType = len(allTYP)

    for ii in range(nType):
        tp = allTYP[ii]
        yy = allBFM[ii]
        ofile = '%s/fpga%d.%s.npy'%(odir, fpga_id, tp)
        print(ofile)

        BFM = np.zeros((nBeam, nAnt, nChan, 2), dtype=np.short)
        BFM[:,:,:,0] = BEQ.reshape((1, nAnt, -1)) * yy.real
        BFM[:,:,:,1] = BEQ.reshape((1, nAnt, -1)) * yy.imag
        np.save(ofile, BFM)

        cBFM = BFM[:,:,:,0] + 1.j*BFM[:,:,:,1]

        # diagnostic plots
        for pt in range(3):
            if (pt==0):     # amp
                ptstr = 'amp'
                z = np.abs(cBFM)
            elif (pt==1):   # pha
                ptstr = 'pha'
                z = np.angle(cBFM)
            elif (pt==2):   # profile
                ptstr = 'prf'

            fig, s2d = plt.subplots(4,4,figsize=(12,9), sharex=True, sharey=True)
            sub = s2d.flatten()

            if (pt<=1):
                for bm in range(nAnt):
                    ax = sub[bm]
                    ax.pcolormesh(CC,YY,z[bm],shading='auto')

                for ii in range(4):
                    ax = s2d[3,ii]
                    ax.set_xlabel('channel')
                    ax = s2d[ii,0]
                    ax.set_ylabel('ant_id')

                fig.suptitle('%s, BFM %s by beams'%(feig, ptstr))

            elif (pt==2):
                for bm in range(nAnt):
                    ax = sub[bm]
                    for ai in range(nAnt):
                        ax.plot(ch, np.abs(cBFM[bm,ai,:]))

                for ii in range(4):
                    ax = s2d[3,ii]
                    ax.set_xlabel('channel')
                    ax = s2d[ii,0]
                    ax.set_ylabel('abs(BFM)')

                fig.suptitle('%s, ant weighting by beams'%(feig,))

            fig.tight_layout(rect=[0,0.03,1,0.95])
            fig.subplots_adjust(wspace=0, hspace=0)
            png = '%s.%s.png' % (ofile, ptstr)
            fig.savefig(png)
            plt.close(fig)




        continue    # skip the bfm file
        matrix = BFM.transpose((2,1,0,3))  # output shape: (nChan, nAnt, nBeam, 2)
        matrix_size = nChan*nAnt*nBeam*2

        buf = struct.pack('<%dh'%matrix_size, *matrix.flatten())
        ofile = '%s.%s.bfm'%(feig, tp)
        print('writing to:', ofile)
        fh = open(ofile, 'wb')
        fh.write(buf)
        fh.close()


