
<<COMMENT


# SH Wang 2023/09/13
# customized script for auto mounting 8x 18TB HDDs at burstt5 server
# use UUID as /dev/sd* may vary

UUID can be checked by 
$ lsblk -f

burstto1 :

NAME FSTYPE FSVER LABEL UUID  FSAVAIL FSUSE% MOUNTPOINTS
sda  xfs  3d172c23-e509-47f1-994a-dfb83473d03e                  
sdb  xfs  d4700bd9-8e32-42b6-934b-9be01d6c6c43  

disks can also be checked by 
$ lsscsi
[6:0:0:0]    disk    ATA      OOS16000G        OOS1  /dev/sdb 
[7:0:0:0]    disk    ATA      OOS16000G        OOS1  /dev/sda 
[N:0:0:1]    disk    CT1000T500SSD8__1              /dev/nvme0n1


COMMENT

#!/bin/bash

# HPE HDD at disk1. Seagate HDDs at later


UUIDs=(
    "d4700bd9-8e32-42b6-934b-9be01d6c6c43"\
    "3d172c23-e509-47f1-994a-dfb83473d03e")
#INDEXs=(1 2 3 4 5 6 7 8)
INDEXs=(1 2)
#SD_START_IDX=a
#SD_STOP_IDX=a
#INDEX=1

#for x in $(eval echo {$SD_START_IDX..$SD_STOP_IDX})
#do
#    TARGET_PATH=/`hostname -s`/disk$INDEX
#    TARGET_NAME=`hostname -s`_disk$INDEX
#    mkdir -p $TARGET_PATH
#    mount -t xfs /dev/sd${x}1 $TARGET_PATH
#    ((INDEX=INDEX+1))
#done
for i in "${!INDEXs[@]}"
do
        # unmount current ones first? 
        TARGET_PATH=/`hostname -s`/disk${INDEXs[$i]}
        TARGET_NAME=`hostname -s`_disk${INDEXs[$i]}
        if [ ! -d "$TARGET_PATH" ]; then
            mkdir -vp ${TARGET_PATH}
        fi

        # Get the current mount point of the device with the specified UUID
        CURRENT_MOUNT_POINT=$(findmnt -nr -o TARGET -S UUID=${UUIDs[$i]})

        # Check if the mount point matches the specified directory
        if [ "$CURRENT_MOUNT_POINT" == "${TARGET_PATH}" ]; then
          echo "The device with UUID ${UUIDs[$i]} has been mounted at ${TARGET_PATH}"
        else
            echo "The device with UUID ${UUIDs[$i]} is not mounted at ${TARGET_PATH}"
            sudo mount -t xfs UUID="${UUIDs[$i]}" ${TARGET_PATH}
            echo "mount -t xfs UUID="${UUIDs[$i]}" ${TARGET_PATH}"
        fi

done

# show result of SATA devices:  T for filesystem type
df -lhT | grep '/dev/sd'
# lsblk -f -m
#sda                                                            16.4T
#└─sda1 xfs            5ba5be1f-6433-43d8-aa92-e03dcb8d072a     16.4T
#sdb                                                            16.4T
#└─sdb1 xfs            d3315621-cb24-44bf-9fac-cec9bc7a16cd     16.4T
#sdc                                                            16.4T
#└─sdc1 xfs            102eccef-894a-4070-bac2-7fcf765cdcd9     16.4T
#sdd                                                            16.4T
#└─sdd1 xfs            badc781f-febe-425c-9919-c3f42fbab6dc     16.4T
#sde                                                            16.4T
#└─sde1 xfs            3487aa41-cd6b-4526-a500-b85de534b88b     16.4T
#sdf                                                            16.4T
#└─sdf1 xfs            80195246-fafd-4d1b-aa6d-1f351613a78f     16.4T
#sdg                                                            16.4T
#└─sdg1 xfs            f3f61783-b7a9-4310-a413-5b345864bd27     16.4T
#sdh                                                            16.4T
#└─sdh1 xfs            d275c429-b613-41e1-be49-09b190c35405     16.4T

# lsscsi
#[0:2:17:0]   disk    SEAGATE  ST18000NM004J    E002  /dev/sda 
#[0:2:18:0]   disk    SEAGATE  ST18000NM004J    E002  /dev/sdb 
#[0:2:19:0]   disk    SEAGATE  ST18000NM004J    E002  /dev/sdc 
#[0:2:20:0]   disk    SEAGATE  ST18000NM004J    E002  /dev/sdd 
#[0:2:33:0]   disk    HPE      MB018000JYDKN    HPD0  /dev/sde 
#[0:2:34:0]   disk    SEAGATE  ST18000NM004J    E002  /dev/sdf 
#[0:2:35:0]   disk    SEAGATE  ST18000NM004J    E002  /dev/sdg 
#[0:2:36:0]   disk    SEAGATE  ST18000NM004J    E002  /dev/sdh
