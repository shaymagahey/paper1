#!/bin/bash -l
#PBS -N cmip6_ssp370
#PBS -A UCSB0022
#PBS -l select=1:ncpus=4:mem=100GB
#PBS -l walltime=4:00:00
#PBS -q casper
#PBS -j oe

export TMPDIR=${SCRATCH}/${USER}/temp
mkdir -p $TMPDIR

module load conda
conda activate unbroken_env

python cmip6_hist_npmm_data.py

