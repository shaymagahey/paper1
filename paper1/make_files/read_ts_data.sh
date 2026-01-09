#!/bin/bash -l
#PBS -N read_ts_data
#PBS -A UCSB0022
#PBS -l select=1:ncpus=4:mem=100GB
#PBS -l walltime=4:00:00
#PBS -q casper
#PBS -j oe

export TMPDIR=${SCRATCH}/${USER}/temp
mkdir -p $TMPDIR

module load conda
conda activate unbroken_env

python read_ts_data_smiles.py


