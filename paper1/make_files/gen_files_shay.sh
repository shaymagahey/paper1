#!/bin/bash -l
#PBS -N gen_files_shay
#PBS -A UCSB0022
#PBS -l select=1:ncpus=4:mem=200GB
#PBS -l walltime=00:60:00
#PBS -q casper
#PBS -j oe

export TMPDIR=${SCRATCH}/${USER}/temp
mkdir -p $TMPDIR

module load conda
conda activate unbroken_env

python gen_fut_cesm2.py 