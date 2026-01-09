import os
from tqdm import tqdm
import cftime
import xarray as xr
import numpy as np
import pickle
import matplotlib as mpl
import matplotlib.pyplot as plt
import os
import cftime
import pandas as pd
from read_tsdata_multiscenario_smiles import read_tsdata_multiscenario_smiles

basedir_processed_MMLEA = '/glade/campaign/cgd/cas/nmaher/'
mods=['access_lens', 'canesm2_lens', 'canesm5_lens', 'cesm1_lens', 'cesm2_lens', 'csiro_mk36_lens', 'ec-earth3_lens', 'gfdl_cm3_lens', 'gfdl_esm2m_v1_lens', 'gfdl_spear_lens', 'ipsl_cm6a_lens', 'miroc6_lens', 'miroc_esm2l_lens','mpi_lens']#]
scenstr=['ssp126','ssp245','ssp370','ssp585','rcp85']

# List all models which ran any given scenario
mods_ssp585=['access_lens','canesm5_lens','ec-earth3_lens','gfdl_spear_lens','ipsl_cm6a_lens','miroc6_lens','miroc_esm2l_lens']
mods_ssp370=['access_lens','canesm5_lens','cesm2_lens','ipsl_cm6a_lens','miroc6_lens','miroc_esm2l_lens']
mods_ssp245=['canesm5_lens','miroc6_lens']
mods_ssp126=['access_lens','canesm5_lens','miroc6_lens']
mods_rcp85=['canesm2_lens','cesm1_lens','csiro_mk36_lens','gfdl_cm3_lens','gfdl_esm2m_v1_lens','mpi_lens']
mods_rcp45=['cesm1_lens','mpi_lens']

regbox=[-90,90,0,360]


#read_tsdata_multiscenario_smiles(regbox,mods_ssp585,'ssp585',basedir_processed_MMLEA,'/glade/scratch/samantha/ENSOemergconstr/')
read_tsdata_multiscenario_smiles(regbox,mods_ssp370,'Amon','tauu','ssp370',basedir_processed_MMLEA,'/glade/derecho/scratch/smagahey/smile/')
#read_tsdata_multiscenario_smiles(regbox,mods_ssp245,'ssp245',basedir_processed_MMLEA,'/glade/scratch/samantha/ENSOemergconstr/')
#read_tsdata_multiscenario_smiles(regbox,mods_ssp126,'ssp126',basedir_processed_MMLEA,'/glade/scratch/samantha/ENSOemergconstr/')
#read_tsdata_multiscenario_smiles(regbox,mods_rcp85,'rcp85',basedir_processed_MMLEA,'/glade/scratch/samantha/ENSOemergconstr/')
#read_tsdata_multiscenario_smiles(regbox,mods_rcp45,'rcp45',basedir_processed_MMLEA,'/glade/scratch/samantha/ENSOemergconstr/')


'''# Loop over models
for m in tqdm(range(len(mods))):    
    # Loop over scenarios    
    for s in range(len(scenstr)):   
        f=os.path.exists('/glade/scratch/samantha/ENSOemergconstr/tas_'+str(regbox[0])+'-'+str(regbox[1])+'N_'+str(regbox[2])+'-'+str(regbox[3])+'E_'+mods[m]+'_'+scenstr[s]+'.nc')          
            
        if f:
            # Read in data
            ens_sst=xr.open_dataset('/glade/scratch/samantha/ENSOemergconstr/tas_'+str(regbox[0])+'-'+str(regbox[1])+'N_'+str(regbox[2])+'-'+str(regbox[3])+'E_'+mods[m]+'_'+scenstr[s]+'.nc')
            
            # Calculate ensemble mean
            ensmn_sst=ens_sst.mean("member")
            
            # Save ensemble mean to new netCDF file
            outfile='/glade/scratch/samantha/ENSOemergconstr/tas_'+str(regbox[0])+'-'+str(regbox[1])+'N_'+str(regbox[2])+'-'+str(regbox[3])+'E_'+mods[m]+'_'+scenstr[s]+'_ensmn.nc'
            print(outfile)
        

            ensmn_sst.to_netcdf(path=outfile)
'''