import xarray as xr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import glob
import xesmf as xe

#**************************************************
# Code for E3SMv2 single forcing data
# Shay Magahey, UCSB, March 2025
# for first chapter/Maya Hoffstadt project
#**************************************************

# /glade/campaign/cgd/ccr/E3SMv2/FV_regridded/v2.FV1.SSP370_0101/ocn/proc/tseries/month_1


#dir="v2.FV1.SSP370_*"
#str2="/ocn/proc/tseries/month_1/"
var="TREFHT"

#mems=np.arange(10,30,1).astype(str)
memsaer=['0101','0151','0201','0301']
memsghg=['0101','0121','0131','0151','0201','0301']
memsthetao=[]
filesthetao=[]
for i in range(len(memsaer)):
    print(memsaer[i])
    basedir="/glade/campaign/cgd/ccr/E3SMv2-SF/FV_regridded/"
    dirsaer="v2.FV1.hist-all-xGHG-xaer_"+memsaer[i]
    restofstr='/atm/proc/tseries/month_1/'
    file="v2.FV1.hist-all-xGHG-xaer_"+memsaer[i]+".eam.h0.TREFHT.185001-201412.nc"
    print(file)
    #dirs=glob.glob(basedir+"v2.FV1.SSP370_0"+mems[i]+"1"+str2+file)
    #print(dirs)
    #filesthetao=[]
    ds=xr.open_dataset(basedir+dirsaer+restofstr+file)
    ds=ds.sel(time=~ds.indexes["time"].duplicated())
    thetao=ds[var]
    filesthetao.append(thetao)
    '''
    for x in range(len(dirs)):
        ds=xr.open_dataset(dirs[x]).sortby('time')
        ds=ds.sel(time=~ds.indexes["time"].duplicated())
        thetao=ds[var]
        filesthetao.append(thetao)
    timesarr=xr.concat(filesthetao,dim='time')
    '''
    #memsthetao.append(timesarr.drop_duplicates('time'))
filesarr=xr.concat(filesthetao,dim='member')

filesarr.to_netcdf('/glade/derecho/scratch/smagahey/ch1data/e3smv2-SF_hist_all_xghg_xaer_'+var+'.1850_20014.nc')
