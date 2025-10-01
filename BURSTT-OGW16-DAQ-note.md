# Note on BURSTT OGW-16 DAQ

2025/09/08-17  S.H. Wang


burstto1 BURSTT_Ogasawara  burstt.oga



# Network Configuration

* PC 133.40.44.169
* PDU 133.40.44.186   --> static IP 167
    burstt  BURSTT4FRB
* FPGA 232   133.40.44.187  --> static IP 168  (DHCP not refershed yet)

* to connect to burstt12, as the Wireguard is not available,
  ```
  ssh ubuntu@114.32.245.32 -p 22924
  ```

# How to start observation after reboot


## mount SATA HDDs

This will be scheuled as daemon during bootup

$  ~/ogw-script/mount_ogw16.sh

which use UUIDs to mount 

```
  $ lsblk -f
  NAME         FSTYPE FSVER LABEL UUID                                   FSAVAIL FSUSE% MOUNTPOINTS
  sda          xfs                3d172c23-e509-47f1-994a-dfb83473d03e     14.4T     1% /burstto1/disk2
  sdb          xfs                d4700bd9-8e32-42b6-934b-9be01d6c6c43       13T    10% /burstto1/disk1
```



FPGA power cycle
  2025-09-13 15:08 LT (UTC+9)


## Configure FPGA 

The following is old version, configuring using lower-level scripts:

1) Load FPGA bitcode

prepare config file with 
```
[board]
macaddr = 00:00:12:30
localip = 10.17.16.8
dest_ip = 10.17.16.24
```
which must be consistent with ARP table at config_arp/

For 16-bit:
```
  (rfsoc) [BURSTT_Ogasawara@burstto1 python_zcu216 (master)]$ python zcu216_100g_config_log.py  133.40.44.187 -c fpga_configs/ogasawara/fpga187_16bit_mts.config
```

For bf16: 
```
  (rfsoc) [BURSTT_Ogasawara@burstto1 python_zcu216 (master)]$ python zcu216_100g_config_log.py 133.40.44.187 -c fpga_configs/ogasawara/fpga187_bf16.config 
```

please add **--quickclock** option if this is the first time to load bitcode after power cycle / reboot.


2) Load BFM
```
  (rfsoc) [BURSTT_Ogasawara@burstto1 python_zcu216 (master)]$ python ~/ogw-script/zcu216_bf16_writeBFM_log.py  133.40.44.187 0 -b fpga0-OGW8x2-20250912-b0-sun_casA -v
```

customized scripts for OGW-16 are at ~/ogw-script/ , which is a Git repo.

To start DAQ with burstt16, please use the customized script  ~/ogw-script/submit16-ogw.sh   (also a symbolic link at ~/rudp16/).

For 16-bit mode, run with the argument "16bit":
```
  $ ~/rudp16/submit16-ogw.sh 16bit
```
For bf16 mode:
```
  $ ~/rudp16/submit16-ogw.sh
```


```
[sudo] password for BURSTT_Ogasawara:
 VMA INFO: ---------------------------------------------------------------------------
 VMA INFO: VMA_VERSION: 9.8.60-1 Release built on Nov  5 2024 00:00:00
 VMA INFO: Cmd Line: /home/BURSTT_Ogasawara/rudp16/bursttd16 -i enp1s0f0np0 -cpu 0 -fpga 0 -out /burstto1/disk1/data -autostart -sum 400 -block 40 -pn 102400 -morethreads
 VMA INFO: OFED Version: MLNX_OFED_LINUX-24.10-3.2.5.0:
 VMA INFO: ---------------------------------------------------------------------------
 VMA INFO: VMA Spec                       Latency                    [VMA_SPEC]
 VMA INFO: Log Level                      INFO                       [VMA_TRACELEVEL]
 VMA INFO: Ring On Device Memory TX       16384                      [VMA_RING_DEV_MEM_TX]
 VMA INFO: Tx QP WRE                      256                        [VMA_TX_WRE]
 VMA INFO: Tx QP WRE Batching             4                          [VMA_TX_WRE_BATCHING]
 VMA INFO: Rx QP WRE                      256                        [VMA_RX_WRE]
 VMA INFO: Rx QP WRE Batching             4                          [VMA_RX_WRE_BATCHING]
 VMA INFO: Rx Poll Loops                  -1                         [VMA_RX_POLL]
 VMA INFO: Rx Prefetch Bytes Before Poll  256                        [VMA_RX_PREFETCH_BYTES_BEFORE_POLL]
 VMA INFO: GRO max streams                0                          [VMA_GRO_STREAMS_MAX]
 VMA INFO: Select Poll (usec)             -1                         [VMA_SELECT_POLL]
 VMA INFO: Select Poll OS Force           Enabled                    [VMA_SELECT_POLL_OS_FORCE]
 VMA INFO: Select Poll OS Ratio           1                          [VMA_SELECT_POLL_OS_RATIO]
 VMA INFO: Select Skip OS                 1                          [VMA_SELECT_SKIP_OS]
 VMA INFO: CQ Drain Interval (msec)       100                        [VMA_PROGRESS_ENGINE_INTERVAL]
 VMA INFO: CQ Interrupts Moderation       Disabled                   [VMA_CQ_MODERATION_ENABLE]
 VMA INFO: CQ AIM Max Count               128                        [VMA_CQ_AIM_MAX_COUNT]
 VMA INFO: CQ Adaptive Moderation         Disabled                   [VMA_CQ_AIM_INTERVAL_MSEC]
 VMA INFO: CQ Keeps QP Full               Disabled                   [VMA_CQ_KEEP_QP_FULL]
 VMA INFO: TCP nodelay                    1                          [VMA_TCP_NODELAY]
 VMA INFO: Avoid sys-calls on tcp fd      Enabled                    [VMA_AVOID_SYS_CALLS_ON_TCP_FD]
 VMA INFO: Internal Thread Affinity       0                          [VMA_INTERNAL_THREAD_AFFINITY]
 VMA INFO: Thread mode                    Single                     [VMA_THREAD_MODE]
 VMA INFO: ---------------------------------------------------------------------------
root      291620  0.0  0.0   3512  1120 ?        Ss   Sep12   0:00 /home/BURSTT_Ogasawara/rudp16/sock2shmd
BURSTT_+  351642  0.0  0.0 221668  2080 pts/0    S+   14:17   0:00 grep sock2shmd
root      351625  0.0  0.0 35664400 2124 ?       R<sl 14:17   0:00 /home/BURSTT_Ogasawara/rudp16/bursttd16 -i enp1s0f0np0 -cpu 0 -fpga 0 -out /burstto1/disk1/data -autostart -sum 400 -block 40 -pn 102400 -morethreads
BURSTT_+  351644  0.0  0.0 221668  2080 pts/0    S+   14:17   0:00 grep bursttd16
```


## Inspect data rate and saved data

Inspect data rate, which should be 6.45 GB/s

Open a new terminal and 

```
(rfsoc) [BURSTT_Ogasawara@burstto1 rudp16]$ ./readshm
```


Test by saving 1-block baseband data
```
(rfsoc) [BURSTT_Ogasawara@burstto1 rudp16]$  ./sendsocket -host 10.24.121.101 -cmd 4 -from -1 -to -1
```


```
$ ls -lh /burstto1/disk1/data/fpga*.bin

```

### Check the Spectra

(bursttda) [BURSTT_Ogasawara@burstto1 sun-16bit-20250912]$ plot_rudp.py --16bit -v fpga0.2025091208*.bin  --ylim 30 90 -n 10000


### Generate 1st BFM

```
(bursttda) [BURSTT_Ogasawara@burstto1 sun-16bit-20250912]$ save_eigenmode.py  fpga0.20250912102500.bin  --blocklen 102400 --rot -5.5 --site ogasawara  -n 40000
```

copy the figures
```
scp BURSTT_Ogasawara@133.40.44.169:/data/wsh/sun-16bit-20250912/*.png  'D:\Research\BURSTT\Ogasawara\202509\'
```



## Troubleshooting


### Data rate is zero at bursttd16

  * FPGA bitcode loaded?
  * Wireshark: Are packet length, source and destination IP correct?


found OS kernal and NIC driver was auto updated at 2025-09-14 
  --> change to backup ASIAA workstation --> solved


### libvma.so not found
  ```
  (rfsoc) [BURSTT_Ogasawara@burstto1 rudp16]$ dnf info libvma
  Last metadata expiration check: 1:17:34 ago on Thu 11 Sep 2025 04:30:20 PM CST.
  Available Packages
  Name         : libvma
  Version      : 9.8.60
  Release      : 1.el9
  Architecture : x86_64
  Size         : 600 k
  Source       : libvma-9.8.60-1.el9.src.rpm
  Repository   : appstream
  Summary      : A library for boosting TCP and UDP traffic (over RDMA
               : hardware)
  URL          : https://github.com/Mellanox/libvma
  License      : GPLv2 or BSD
  Description  : libvma is a LD_PRELOAD-able library that boosts performance
               : of TCP and UDP traffic. It allows application written over
               : standard socket API to handle fast path data traffic from
               : user space over Ethernet and/or Infiniband with full network
               : stack bypass and get better throughput, latency and
               : packets/sec rate.
               :
               : No application binary change is required for that.
               : libvma is supported by RDMA capable devices that support
               : "verbs" IBV_QPT_RAW_PACKET QP for Ethernet and/or IBV_QPT_UD
               : QP for IPoIB.

  (rfsoc) [BURSTT_Ogasawara@burstto1 rudp16]$ sudo dnf install libvma
  [sudo] password for BURSTT_Ogasawara:
  Last metadata expiration check: 3:28:04 ago on Thu 11 Sep 2025 02:20:22 PM CST.
  Dependencies resolved.
  ============================================================================
   Package        Architecture   Version              Repository         Size
  ============================================================================
  Installing:
   libvma         x86_64         9.8.60-1.el9         appstream         600 k

  Transaction Summary
  ============================================================================
  Install  1 Package

  Total download size: 600 k
  Installed size: 1.5 M
  Is this ok [y/N]: y
  Downloading Packages:
  libvma-9.8.60-1.el9.x86_64.rpm              2.0 MB/s | 600 kB     00:00
  ----------------------------------------------------------------------------
  Total                                       655 kB/s | 600 kB     00:00
  Running transaction check
  Transaction check succeeded.
  Running transaction test
  Transaction test succeeded.
  Running transaction
    Preparing        :                                                    1/1
    Installing       : libvma-9.8.60-1.el9.x86_64                         1/1
    Running scriptlet: libvma-9.8.60-1.el9.x86_64                         1/1
    Verifying        : libvma-9.8.60-1.el9.x86_64                         1/1

  Installed:
    libvma-9.8.60-1.el9.x86_64

  Complete!
```


------


### bursttd16 not starting 

--> kill sock2shmd and remove /dev/hugepages/fpga0

--> it works 


-----

### Rocky Linux with GUI

$ sudo dnf groupinstall "Server with GUI" 

To start GUI without reboot

$ startx



# Schedule Observation

update /data/kylin/bin/pyplanet.py by adding new site for Ogasawara at function obsSite():

```
        elif (site == 'ogasawara'): # SH: 2024/12/23  GCP #2
            obs.long         = '142.216932'
            obs.lat         = '+27.092032'
            obs.elevation   = 261.459 
```



```
(bursttda) [BURSTT_Ogasawara@burstto1 python_zcu216]$ obs_planner.py  sun b0329+54 crab 3c48 3c147 casA cyga -d 250912 --site ogasawara
=======
 SITE: ogasawara
 DATE:  2025-09-12
 Limit:  0.  deg
 sort by: t_set
 * times are shown in local time (tz:8) *
=======
#NAME        RA_2000       DEC_2000      El_deg   T_trans    T_rise     T_set
3c48          1:37:41.30    33:09:35.1    83.80   00:42:32   17:25:13   08:03:47
casA         23:23:27.94    58:48:42.4    58.14   22:28:23   12:37:14   08:23:28
crab          5:34:31.95    22:00:52.2    84.94   04:38:48   21:52:07   11:29:24
b0329+54      3:32:59.34    54:34:45.0    62.43   02:38:01   17:34:46   11:45:11
3c147         5:42:36.14    49:51:07.2    67.23   04:47:17   20:19:17   13:19:14
sun          11:20:26.93     4:15:27.2    67.03   10:27:27   04:18:09   16:36:47
cyga         19:59:28.36    40:44:02.1    76.28   19:04:40   11:21:05   02:48:14
```

convert the elevation angles to zenith angles for BFM generation


```

```

copy BFM/



### Schedule baseband data recording at specified time interval


with log file:
python loop_dump2d.py 10801 -w 120 > /home/BURSTT_Ogasawara/shwang/log/obs_log-casA-20250913.txt 2>&1

```
(bursttda) [BURSTT_Ogasawara@burstto1 python_zcu216]$ echo "python loop_dump2d.py 10801 -w 12
0" | at 21:00 091225
warning: commands will be executed using /bin/sh
job 5 at Fri Sep 12 21:00:00 2025
```

To check the queued jobs by at command
```
(bursttda) [BURSTT_Ogasawara@burstto1 python_zcu216]$ atq
5       Fri Sep 12 21:00:00 2025 a BURSTT_Ogasawara
```
or use SH's script 
```
$ lsat loop
```

### Schedule intensity data recording

The data is saved to /`hostname -s`/intensity

```
echo "python intensity2disk.py  0 18001 -v > /home/BURSTT_Ogasawara/shwang/log/obs_log-crab_b0329-20250916.txt 2>&1" | at 01:00 091625
```


# Data Analysis


## SEFD

## Convert partial baseband data to intensity and show waterfall plots

plot_intensity.py  sun-bf16-20250913 -n 10000 --blocklen 102400 --ooff -2 --zlim 1.0 1.6

this convert 10000-packet baseband data to intensity for each file.






# System Setup 



## Download rudp16 from GRN

  $ make clean
  $ module add compiler
  $ make all

  link OGW script
    (bursttda) [BURSTT_Ogasawara@burstto1 rudp16 (main)]$ ln -vs /home/BURSTT_Ogasawara/ogw-script/submit16-ogw.sh   ./


2025-09-16 10:35 LT (UTC+9)  change rudp16 to GRN version
  previous OGW version at ~/rudp16-ogw-original-20250915


## Create Data Folders


$ ~/shwang/script/createDataDir.sh 
which will create subfolders beam, intensity

## Web monitor setup

git clone https://github.com/IAA-BURSTT/burstt-util-script-wsh.git

if cannot resolve  github.com ,  edit /etc/resolv.conf by adding
  nameserver 8.8.8.8
  nameserver 1.1.1.1


Station config in JSON file
  (bursttda) [BURSTT_Ogasawara@burstto1 script (master)]$ ln -fsv /home/BURSTT_Ogasawara/shwang/script/config/Stn-OGW.json  config/StationConfig.json



### crontab 

### FPGA IP prefix

### FPGA temperature

  upload script to FPGA

    (bursttda) [BURSTT_Ogasawara@burstto1 script (master)]$ scp ./get_temp_rfsoc.py casper@133.40.44.187:./

  SSH key authentication
    (bursttda) [BURSTT_Ogasawara@burstto1 script (master)]$ ssh-copy-id  -i ~/.ssh/id_rsa.pub  casper@133.40.44.187
  To verify:
    (bursttda) [BURSTT_Ogasawara@burstto1 script (master)]$ ssh casper@133.40.44.187
                               

### Upload monitoring data to burstt12


Set the default port number for SSH and rsync so that we don't need to specify it. This is also to keep the monitoring scripts more general to all stations

Edit:
  vi ~/.ssh/config

  # burstt12 as monitor server
  Host 114.32.245.32
    Port 22924


SSH key authentication 
  (bursttda) [BURSTT_Ogasawara@burstto1 script (master)]$ ssh-copy-id -i ~/.ssh/id_rsa.pub  -p 22924 ubuntu@114.32.245.32


### plotly

  /opt/python/miniconda3/envs/bursttda/bin/pip install plotly


## PDU


## Format disk to XFS file system
```
  [BURSTT_Ogasawara@burstto1 ~]$ lsblk -f
  NAME             FSTYPE FSVER LABEL UUID                                   FSAVAIL FSUSE% MOUNTPOINTS
  sda              xfs                d4700bd9-8e32-42b6-934b-9be01d6c6c43
  sdb
  nvme0n1
  ├─nvme0n1p1      vfat   FAT32       63F2-9CEA                               591.8M     1% /boot/efi
  ├─nvme0n1p2      xfs                5895fa79-e4ec-4694-9132-5eadb9c2f802    364.1M    62% /boot
  └─nvme0n1p3      LVM2_m LVM2        TC6JlG-0Dsh-1pC0-riTG-9JGT-3k9L-33GumF
    ├─rl_burstt-root
    │              xfs                f9173e7f-6dae-42d5-80fc-69b923e89a34     58.1G    52% /
    ├─rl_burstt-swap
    │              swap   1           4b994b22-0385-44b9-b5fd-f5b42f6a86c4                  [SWAP]
    └─rl_burstt-data
                   xfs                4f5fc4a0-508e-4f00-88a3-8032d7c01495    791.1G     1% /data

```

  Format the disk 
    (bursttda) [BURSTT_Ogasawara@burstto1 ~]$ sudo mkfs.xfs -f [where the empty disk is, e.g., /dev/sd_  ]

```
  (bursttda) [BURSTT_Ogasawara@burstto1 ~]$ lsblk -f
  NAME             FSTYPE FSVER LABEL UUID                                   FSAVAIL FSUSE% MOUNTPOINTS
  sda              xfs                d4700bd9-8e32-42b6-934b-9be01d6c6c43
  sdb              xfs                3d172c23-e509-47f1-994a-dfb83473d03e
```

## Set up default OS kernel at boot 


identify the kernels installed on your system and their corresponding indices or filenames.
```
(bursttda) [BURSTT_Ogasawara@burstto1 rudp16 (main)]$ sudo grubby --info=ALL | grep -E "^kernel|^index"
[sudo] password for BURSTT_Ogasawara: 
index=0
kernel="/boot/vmlinuz-5.14.0-570.39.1.el9_6.x86_64"
index=1
kernel="/boot/vmlinuz-5.14.0-570.22.1.el9_6.x86_64"
index=2
kernel="/boot/vmlinuz-5.14.0-427.13.1.el9_4.x86_64"
index=3
kernel="/boot/vmlinuz-0-rescue-df21b345ffd740dcaabdeddceb012758"
```

set the default kernel

```
(bursttda) [BURSTT_Ogasawara@burstto1 rudp16 (main)]$ sudo grubby --set-default="/boot/vmlinuz-5.14.0-570.22.1.el9_6.x86_64"
The default is /boot/loader/entries/df21b345ffd740dcaabdeddceb012758-5.14.0-570.22.1.el9_6.x86_64.conf with index 1 and kernel /boot/vmlinuz-5.14.0-570.22.1.el9_6.x86_64
```

Then
```
sudo reboot
```