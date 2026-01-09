# Read in zonal wind stress information for all SMILE ensembles in Maher et al. (2022)
# added to shay directory Feb25
import os
from tqdm import tqdm
import cftime
import xarray as xr
import numpy as np
import pickle
from datetime import datetime
import pandas as pd


# Define everything as a function
def read_psldata_multiscenario_smiles(regbox,mods,scenstr,basedir_processed_MMLEA,outfiledir):
    
    print(scenstr)
    
    # Loop over models
    for m in tqdm(range(len(mods))):  
        print(mods[m])
        psl=[]
        member=[]

        # List all files in directories associated with each model        
        if 'e3sm' in mods[m]:
            # E3SM1, 2: ensemble members are in individual directories
            if "v1" in mods[m]:
                moddir='/glade/campaign/cgd/ccr/E3SMv1-LE/CMOR/historical/'
                moddirssp='/glade/campaign/cgd/ccr/E3SMv1-LE/CMOR/ssp370/'
            else:
                moddir='/glade/campaign/cgd/ccr/E3SMv2/FV_regridded/'
                moddirssp='/glade/campaign/cgd/ccr/E3SMv2/FV_regridded/'  
            
            f=os.listdir(moddir)
            print("list all members")
            print(f)

            # Loop over historical ensemble members which contain a corresponding SSP portion
            if "v2" in mods[m]:
                mems=[h for h in f if "historical" in h and "smbb" not in h]
            else:
                mems=[h for h in f]

            for mem in mems:
            #for mem in mems[0:6]:
                print("mem")
                print(mem)                
                f=[]
                mempsl=[]
                
                # List files for this ensemble member (historical portion)
                if "v1" in mods[m]:
                    vtmp=os.listdir(moddir+mem+'/Amon/psl/gr/')
                    f=os.listdir(moddir+mem+'/Amon/psl/gr/'+vtmp[0]+'/')
                    print(f)

                    memssp=mem
                else:
                    ftmp=os.listdir(moddir+mem+'/atm/proc/tseries/month_1/')
                    f=[h for h in ftmp if ".PSL." in h]
                    print(f)

                    memssp=mem.replace('historical','SSP370')     
                    print(memssp)

                # Check for directory existence: historical AND SSP
                if f and (os.path.exists(moddirssp+memssp+'/Amon/psl/gr/') or os.path.exists(moddirssp+memssp+'/atm/proc/tseries/')):
                    member.append(mem)
                    
                    # READ IN HISTORICAL DATA
                    for hf in f:
                        print(hf)
                        if "v1" in mods[m]:
                            mytos=xr.open_dataset(moddir+mem+'/Amon/psl/gr/'+vtmp[0]+'/'+hf).psl.squeeze()
                        else:
                            mytos=xr.open_dataset(moddir+mem+'/atm/proc/tseries/month_1/'+hf).PSL.squeeze()
                        
                        # Restrict to specified region
                        mask_lon = (mytos.lon >= regbox[2]) & (mytos.lon <= regbox[3])
                        mask_lat = (mytos.lat >= regbox[0]) & (mytos.lat <= regbox[1])
                        hpsl=mytos.where(mask_lon & mask_lat, drop=True).squeeze()
                        mempsl.append(hpsl)
                
                    # List files for this ensemble member (SSP portion)
                    if "v1" in mods[m]:
                        vtmp=os.listdir(moddirssp+memssp+'/Amon/psl/gr/')
                        f=os.listdir(moddirssp+memssp+'/Amon/psl/gr/'+vtmp[0]+'/')
                        print("ssp data")
                        print(f)

                        memssp=mem
                    else:
                        print(moddirssp+memssp+'/atm/proc/tseries/month_1/')
                        ftmp=os.listdir(moddirssp+memssp+'/atm/proc/tseries/month_1/')
                        f=[h for h in ftmp if ".PSL." in h]
                        #print("ssp data")
                        #print(f)
        
                    # Read IN SSP DATA
                    for hf in f:
                        print(hf)
                        if "v1" in mods[m]:
                            mytos=xr.open_dataset(moddirssp+memssp+'/Amon/psl/gr/'+vtmp[0]+'/'+hf).psl.squeeze()
                        else:
                            mytos=xr.open_dataset(moddirssp+memssp+'/atm/proc/tseries/month_1/'+hf).PSL.squeeze()

                        # Restrict to specified region
                        mask_lon = (mytos.lon >= regbox[2]) & (mytos.lon <= regbox[3])
                        mask_lat = (mytos.lat >= regbox[0]) & (mytos.lat <= regbox[1])
                        hpsl=mytos.where(mask_lon & mask_lat, drop=True).squeeze()
                        mempsl.append(hpsl)       

                    # Concatenate everything with respect to time
                    #mempsl=xr.concat(mempsl,dim="time")
                    mempsl=xr.combine_by_coords(mempsl, join="override", combine_attrs = "drop_conflicts")

                    # Make variable names consistent
                    if "v2" in mods[m]:
                        mempsl = mempsl.rename({'PSL': 'psl'})

                    # Add to list
                    psl.append(mempsl)
        else:
            # Non-E3SM models: all members in a single directory
            moddir=basedir_processed_MMLEA+mods[m]+'/Amon/psl/'   
            moddirssp=moddir
            f=os.listdir(basedir_processed_MMLEA+mods[m]+'/Amon/psl/')
       
            if "cesm1" in mods[m]:
                if ("85" in scenstr) or ("8.5" in scenstr):
                    hfiles=[h for h in f if "historical" in h and "192001-210012" in h and "rcp85" in h]   
                elif ("45" in scenstr) or ("4.5" in scenstr):
                    hfiles=[h for h in f if "historical" in h and "192001" in h and "rcp45" in h]   
                    print(hfiles)
            else:            
                if "cesm2" in mods[m]:
                    hfiles=[h for h in f if "hist" in h and "smbb" in h]
                else:
                    hfiles=[h for h in f if "historical" in h]
                    
                    
            # Loop over all files for a given model
            for hf in hfiles:
                print(hf)
                # Determine whether to include this member based on whether it has both a historical and an SSP portion                     
                txt=hf.split("_")
        
                # Get portion of filename corresponding to the ensemble member number
                if "cesm2" in mods[m]:
                    mem=txt[6]
                elif ("cesm1" in mods[m]) or ("canesm2" in mods[m]) or ("gfdl" in mods[m]):
                    mem=txt[5]
                elif "csiro" in mods[m] or "mpi" in mods[m]:
                    mem=txt[5]
                else:
                    mem=txt[4]

                print(mem)
                                        
                # Pick out the files that go with the future projection part of the run
                if "585" in scenstr:
                    hfut=[h for h in f if mem in h and ("ssp585" in h or "SSP585" in h) and "g025" in h]  
                elif "370" in scenstr:
                    if "cesm2" in mods[m]:
                        hfut=[h for h in f if mem in h and ("ssp370" in h or "SSP370" in h) and "g025" in h]    
                    else:
                        if not "miroc" in mods[m]:
                            hfut=[h for h in f if mem in h and ("ssp370" in h or "SSP370" in h) and "g025" in h]  
                        else:
                            hfut=[h for h in f if mem in h and ("ssp370" in h or "SSP370" in h) and "g025" in h]  
                        
                elif "245" in scenstr:
                    hfut=[h for h in f if mem in h and ("ssp245" in h or "SSP245" in h) and "g025" in h] 
                elif "126" in scenstr:
                    hfut=[h for h in f if mem in h and ("ssp126" in h or "SSP126" in h) and not "2300" in h  and "g025" in h]    
                elif ("85" in scenstr) or ("8.5" in scenstr):
                    if "cesm1" in mods[m]:
                        hfut=[h for h in f if mem in h and ("rcp85" in h or "RCP85" in h or "RCP8.5" in h or "rcp8.5" in h) and "192001" in h and "g025" in h]         
                    else:
                        hfut=[h for h in f if mem in h and ("rcp85" in h or "RCP85" in h or "RCP8.5" in h or "rcp8.5" in h) and "g025" in h]    
                elif ("45" in scenstr) or ("4.5" in scenstr):
                    hfut=[h for h in f if mem in h and ("rcp45" in h or "RCP45" in h or "RCP4.5" in h or "rcp4.5" in h ) and "g025" in h]  
                    print("hfut")
                    print(hfut)
                            
                # If the ensemble contains future projection information, do calculations for it
                if hfut:
                    print(hfut)
                    member.append(mem)
                    hfssp=hfut[0]
            
                    # READ IN HISTORICAL DATA
                    mytos=xr.open_dataset(moddir+hf).psl.squeeze()

                    # Read in specified region
                    mask_lon = (mytos.lon >= regbox[2]) & (mytos.lon <= regbox[3])
                    mask_lat = (mytos.lat >= regbox[0]) & (mytos.lat <= regbox[1])
                    hpsl=mytos.where(mask_lon & mask_lat, drop=True).squeeze()

                    if str(hpsl.dims[0]) == "ncl0":
                        hpsl = hpsl.rename({'ncl0': 'time'})

                    # Exclude data of the wrong scenario (MPI RCP4.5 only)
                    if "mpi" in mods[m] and "rcp45" in scenstr:
                        hpsl=hpsl.sel(time=slice('1850-01-01','2005-12-31'))     

                    if not str(hfssp) == str(hf):
                        # READ IN SSP DATA
                        mytos=xr.open_dataset(moddirssp+hfssp).psl.squeeze()

                        # Region of interest
                        mask_lon = (mytos.lon >= regbox[2]) & (mytos.lon <= regbox[3])
                        mask_lat = (mytos.lat >= regbox[0]) & (mytos.lat <= regbox[1])
                        ssp_psl=mytos.where(mask_lon & mask_lat, drop=True).squeeze()
            
                        #hpsl=xr.concat([hpsl,ssp_psl],dim="time")
                        hpsl=xr.combine_by_coords([hpsl,ssp_psl], join="override", combine_attrs = "drop_conflicts")
                        #print(hpsl.time)

                    psl.append(hpsl)
                    
        if len(psl) > 0:  
            
            # Make xarray DataArrays if data actually exists
            ens_psl=xr.concat(psl,dim='member')
            
            # Add member information as a coordinate
            ens_psl=ens_psl.assign_coords({"member": member})
            
            if "gfdl_esm2m" in mods[m]:
            # Convert to Dataset
                ens_psl = ens_psl.to_dataset()
            
                ens_psl['time'] = ens_psl.time
                ens_psl.set_coords("time")  
                ens_psl.assign_coords({"time": ens_psl.time})

                # put better time values in since ESM2M got messed somehow
                start_date = datetime.strptime("1950-1-1", "%Y-%m-%d")
                end_date = datetime.strptime("2100-12-31", "%Y-%m-%d")
                ens_psl['time'] = pd.date_range(start_date, end_date, freq='M')                

            print(ens_psl)
            
            # Convert calendars
            if "cesm" in mods[m] or "canesm" in mods[m] or "gfdl_cm3" in mods[m]:
                resampled = ens_psl.resample(time="MS").mean()
                ens_psl['time']=resampled.indexes['time'].to_datetimeindex()
                        
            # Save data in netCDF file for use later
            outfile=outfiledir+'psl_'+str(regbox[0])+'-'+str(regbox[1])+'N_'+str(regbox[2])+'-'+str(regbox[3])+'E_'+mods[m]+'_'+scenstr+'.nc'
            print(outfile)

            print("psl data")
            print(ens_psl)
            ens_psl.to_netcdf(path=outfile)
            
            # Calculate ensemble mean
            ensmn_psl=ens_psl.mean("member")
            
            # Save ensemble mean to new netCDF file
            outfile=outfiledir+'psl_'+str(regbox[0])+'-'+str(regbox[1])+'N_'+str(regbox[2])+'-'+str(regbox[3])+'E_'+mods[m]+'_'+scenstr+'_ensmn.nc'
            print(outfile)

            ensmn_psl.to_netcdf(path=outfile)

    
