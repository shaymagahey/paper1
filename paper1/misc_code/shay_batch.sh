#!/bin/bash -l
### Job Name
#PBS -N shay_job
### Charging account
#PBS -A UCSB0018
### Request one chunk of resources with 1 CPU and 10 GB of memory
#PBS -l select=1:ncpus=4:mem=100GB
### Allow job to run up to 30 minutes
#PBS -l walltime=60:00
### Route the job to the casper queue
#PBS -q casper
### Join output and error streams into single file
#PBS -j oe

###export TMPDIR=${SCRATCH}/temp
###mkdir -p ${TMPDIR}

### Load Conda/Python module and activate NPL environment
source activate unbroken_env

### Run analysis script
python gen_e3smv1_data.py 
