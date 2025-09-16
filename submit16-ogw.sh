#!/bin/bash

# default to use 2 threads, with -morethreads will add another thread for receiving packets + memcpy
# send command via sendscoket -host host -cmd cmd -out out_dir when everything is ready, i.e., correct NIC names, block number, and status ready (0) are shown from readshm 
# to check number of free hugepage, cat /sys/devices/system/node/node*/hugepages/hugepages-1048576kB/free_hugepages

#sudo ./sock2shmd

TARGET_PATH=`hostname -s`
BLOCKLEN=102400
#BLOCKLEN=204800  # SH: should I change?
#NBLOCK=80
NBLOCK=40 # SH: smaller for test
SUM=400
#USE_NUMA=1	# 1 or 0
USE_NUMA=0	# 1 or 0


DAQMode="${1}"

if [ "${DAQMode}" = "16bit" ]; then

	O16bit="-16bit -nointegral"
	echo "starting bursttd16 for 16-bit calibration with option [${O16bit}]"
	
else
	echo "start bursttd16 for 16-ch beamforming (bf16)"
	O16bit=""	
fi

#====== SH: Please change manually
#IS16bit=0	# 1 or 0
#IS16bit=1	# 1 or 0
#======

#if [ "$IS16bit" == "1" ]; then
#	O16bit="-16bit -nointegral"
#else
#	O16bit=""
#fi


if [ "$USE_NUMA" == "1" ]; then

	## for numa=on (with SW) case
	# SH: add -morethreads
	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so numactl --membind=0 /home/BURSTT_Ogasawara/rudp16/bursttd16 -i enp1s0f0np0 -cpu  0 -fpga 0 -out /$TARGET_PATH/disk1/data/ -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit -morethreads
#	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so numactl --membind=0 /home/BURSTT_Ogasawara/rudp16/bursttd16 -i ens2f1np1 -cpu 16 -fpga 1 -out /$TARGET_PATH/disk2/data/ -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit
#	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so numactl --membind=1 /home/BURSTT_Ogasawara/rudp16/bursttd16 -i ens4f0np0 -cpu 32 -fpga 2 -out /$TARGET_PATH/disk3/data/ -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit
#	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so numactl --membind=1 /home/BURSTT_Ogasawara/rudp16/bursttd16 -i ens4f1np1 -cpu 48 -/home/ubuntu/burstt-log/figures/accum_spec_20250915_065725_fpga187.pngfpga 3 -out /$TARGET_PATH/disk4/data/ -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit
else

	## for numa=off (without SW) case
	# SH: add -morethreads

	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so /home/BURSTT_Ogasawara/rudp16/bursttd16 -i enp1s0f0np0 -cpu  0 -fpga 0 -out /$TARGET_PATH/disk1/data -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit -morethreads

	# SH: 202509: test FPGA 232 to port1
	#sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so /home/BURSTT_Ogasawara/rudp16/bursttd16 -i enp1s0f1np1 -cpu  16 -fpga 1 -out /$TARGET_PATH/disk2/data -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit -morethreads

	# test: no VMA
	#sudo /home/BURSTT_Ogasawara/rudp16/bursttd16 -i enp1s0f0np0 -cpu  0 -fpga 0 -out /$TARGET_PATH/disk1/data -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit -morethreads


#	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so /home/BURSTT_Ogasawara/rudp16/bursttd16 -i ens2f0np0 -cpu  0 -fpga 0 -out /$TARGET_PATH/disk1/data/ -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit
#	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so /home/BURSTT_Ogasawara/rudp16/bursttd16 -i ens2f1np1 -cpu 16 -fpga 1 -out /$TARGET_PATH/disk2/data/ -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit
#	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so /home/BURSTT_Ogasawara/rudp16/bursttd16 -i ens4f0np0 -cpu 32 -fpga 2 -out /$TARGET_PATH/disk3/data/ -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit
#	sudo VMA_SPEC=latency LD_PRELOAD=/usr/lib64/libvma.so /home/BURSTT_Ogasawara/rudp16/bursttd16 -i ens4f1np1 -cpu 48 -fpga 3 -out /$TARGET_PATH/disk4/data/ -autostart -sum $SUM -block $NBLOCK -pn $BLOCKLEN $O16bit

fi


sudo chmod 666 /dev/hugepages/fpga0
sudo chmod 666 /dev/hugepages/fpga1
#sudo chmod 666 /dev/hugepages/fpga2
#sudo chmod 666 /dev/hugepages/fpga3

ps aux |grep sock2shmd
ps aux |grep bursttd16

