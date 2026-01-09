import xarray as xr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import glob
import xesmf as xe


basedirhist='/glade/campaign/cgd/ccr/E3SMv1-LE/CMOR/historical/'
basedirfut='/glade/campaign/cgd/ccr/nanr/CMOR/E3SM-1-0/ssp370/'
# /glade/campaign/cgd/ccr/nanr/CMOR/E3SM-1-0/ssp370/r1i2p2f1/Amon/tas/gr/v20230606
# /glade/campaign/cgd/ccr/E3SMv1-LE/CMOR/historical/r1i2p2f1/Amon/tas/gr/v20230113
memnums=['1','3','4','7','8','10','11','13','14','15','16','17','18','19','20']
domain='Amon'
var='wap'
memspi=[]
mems=[]
for i in range(len(memnums)):
    print('member=',i)
    # get all the data for all the members for this model
    #dirshist=glob.glob(basedirhist+'r'+memnums[i]+'i2p2f1/'+domain+'/'+var+'/'+'gr/'+'v*/*.nc')
    dirs=glob.glob(basedirfut+'r'+memnums[i]+'i2p2f1/'+domain+'/'+var+'/'+'gr/'+'v*/*.nc')
    timevar=[]
    futvar=[]
    # need to add loop for members? jard to 
    print('adding all files together for this member')
    for x in range(len(dirs)): # open data for each file
        dsh=xr.open_dataset(dirs[x]).sortby('time') # all the time datasets for this member
        #print(dirshist)
        #print(dsh)
        VARH=dsh[var].sel(lat=slice(-2,2),lon=slice(120,280))
        #print(pivar)
        timevar.append(VARH) # append data for each file
    '''
    for y in range(len(dirsfut)): # open data for each file
        #print(dirsfut)
        dsf=xr.open_dataset(dirsfut[y]).sortby('time')
        VARF=dsf[var] #.isel(plev=0)
        futvar.append(VARF)
    '''
    
    alltimes=xr.concat(timevar,dim='time') #error at number 11
    #alltimes_fut=xr.concat(futvar,dim='time')
    
    mems.append(alltimes)
    #memsfut.append(alltimes_fut)
    print('******************************')
mems_cleaned = [da.sel(time=~da.time.to_index().duplicated()) for da in mems]
mems_arr=xr.concat(mems_cleaned,dim='member')
#memsfut_arr=xr.concat(memsfut_cleaned,dim='member')


#alltimes=xr.concat([memspi_arr,memsfut_arr],dim='time')
vartime=mems_arr.sel(time=slice('2070-01','2099-12'))
path_to_your_scratch='/glade/derecho/scratch/smagahey/ch1data/'
# BE CAREFUL: scratch storage is temporary. 180 days?


vartime.to_netcdf('/glade/work/smagahey/UCSB/codes/generated_files/'+var+'_2070_2100_2N2S_120W_180W_e3smv1_lens.nc')