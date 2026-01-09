import cftime
import xarray as xr
import numpy as np
import pandas as pd
import glob
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import time
import statsmodels.api as sm
from scipy.linalg import svd
#from ultimate_composite_functions import select_events,var_composites,get_masks
from calc_npmm_npo import regress_out, calc_npmm

timesfut=["2070-01","2099-12"]
timespi=["1850-01","1879-12"]
tipast=["1850-01","2015-01"]
timespd=["1980-01","2009-12"]
tissp=["2015-01","2100-01"]
ep=[-5,5,210,270] #Nino3
n34=[-5,5,190,240] # nino3.4?
n4=[-5,5,160,210]
pac=[-5,5,120,280]
regbox=[-40,40,90,300]
npmmreg=[-21,35,175,265]
#npmmreg=[15,25,210,240] # amaya: 15-25,150-120W which is 210-240

basedir="/glade/collections/cmip/CMIP6/ScenarioMIP/"
centers=['MIROC']
models=["MIROC6"]
scen='ssp370'

# get U wind
var="ua"
mems=np.arange(0,2).astype(str) # only 3 m3embers for MIROC6 with ua, va, and tas
restofstr="/Amon/"+var+"/gn/v20190627/"
umems=[]
for i in range(len(mems)):
    filestr=var+"_Amon_"+model+"_ssp370_r"+mems[i]+"i1p1f1_gn_*.nc"
    file=basedir+centers+'/'+models+'/'+scen+'/'+"r"+mems[i]+"i1p1f1"+restofstr+var+"/"+filestr
    ds=xr.open_dataset(file)
    ua=ds[var].isel(plev=0).sel(lat=slice(npmmreg[0],npmmreg[1]),lon=slice(npmmreg[2],npmmreg[3]),time=slice(timesfut[0],timesfut[1]))
    umems.append(ua)

uvars=xr.concat(umems,dim='member')

# get v wind
var="va"    
restofstr="/Amon/"+var+"/gn/v20190627/"
vmems=[]
for i in range(len(mems)):
    filestr=var+"_Amon_"+model+"_ssp370_r"+mems[i]+"i1p1f1_gn_*.nc"
    file=basedir+centers+'/'+models+'/'+scen+'/'+"r"+mems[i]+"i1p1f1"+restofstr+var+"/"+filestr
    ds=xr.open_dataset(file)
    va=ds[var].isel(plev=0).sel(lat=slice(npmmreg[0],npmmreg[1]),lon=slice(npmmreg[2],npmmreg[3]),time=slice(timesfut[0],timesfut[1]))
    umems.append(va)

vvars=xr.concat(vmems,dim='member')

# get tas

var="tas"    
restofstr="/Amon/"+var+"/gn/v20190627/"
tmems=[]
for i in range(len(mems)):
    filestr=var+"_Amon_"+model+"_ssp370_r"+mems[i]+"i1p1f1_gn_*.nc"
    file=basedir+centers+'/'+models+'/'+scen+'/'+"r"+mems[i]+"i1p1f1"+restofstr+var+"/"+filestr
    ds=xr.open_dataset(file)
    ta=ds[var].sel(lat=slice(npmmreg[0],npmmreg[1]),lon=slice(npmmreg[2],npmmreg[3]),time=slice(timesfut[0],timesfut[1]))
    umems.append(ta)

tvars=xr.concat(tmems,dim='member')

npmmvars=xr.Dataset({'ua':uvars,'va':vvars,'tas':tvars})

npmmvars.to_netcdf('miroc6_ua_va_tas_ssp370.nc')
