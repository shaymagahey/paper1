#!/bin/bash -l
#PBS -N gen_files_shay2
#PBS -A UCSB0022
#PBS -l select=1:ncpus=4:mem=100GB
#PBS -l walltime=4:00:00
#PBS -q casper
#PBS -j oe

export TMPDIR=${SCRATCH}/${USER}/temp
mkdir -p $TMPDIR

module load conda
conda activate unbroken_env

python e3smv2-atm-get-data-hist.py
