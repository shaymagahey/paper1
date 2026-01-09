# Read in temperature information for all SMILE ensembles in Maher et al. (2022)

import os
from tqdm import tqdm
import cftime
import xarray as xr
import numpy as np
import pickle

# Define everything as a function
def read_tsdata_multiscenario_smiles(regbox,mods,var,dom,scenstr,basedir_processed_MMLEA,outfiledir):

    print(mods)

    # Loop over models
    for m in tqdm(range(len(mods))):  
        print(mods[m])
        sst=[]
        member=[]

        # List all files in directories associated with each model        
        # Non-E3SM models: all members in a single directory
        moddir = basedir_processed_MMLEA+mods[m]+'/'+dom+'/'+var+'/'  
        moddirssp = moddir
        f = os.listdir(basedir_processed_MMLEA+mods[m]+'/'+dom+'/'+var+'/')

        if "cesm1" in mods[m]:
            if ("85" in scenstr) or ("8.5" in scenstr):
                hfiles = [h for h in f if "historical" in h and "192001-210012" in h and "rcp85" in h]   
            elif ("45" in scenstr) or ("4.5" in scenstr):
                print("this is RCP4.5")
                hfiles = [h for h in f if "historical" in h and "192001" in h and "rcp45" in h]   
                print(hfiles)
        else:
            if "cesm2" in mods[m]:
                hfiles = [h for h in f if "hist" in h and "smbb" in h]
            else:
                hfiles = [h for h in f if "historical" in h]

        # Loop over all files for a given model
        for hf in hfiles:
            print(hf)
            # Determine whether to include this member based on whether it has both a historical and an SSP portion                     
            txt = hf.split("_")

            # Get portion of filename corresponding to the ensemble member number
            if "cesm2" in mods[m]:
                mem=txt[6]
            elif ("cesm1" in mods[m]) or ("canesm2" in mods[m]) or ("gfdl" in mods[m]) or ("mpi" in mods[m]):
                mem=txt[5]
            elif "csiro" in mods[m]:
                mem=txt[5]
            else:
                mem=txt[4]
                                        
            # Pick out the files that go with the future projection part of the run
            if "585" in scenstr:
                if "spear" in mods[m] or "miroc" in mods[m]:
                        hfut=[h for h in f if mem in h and ("ssp585" in h or "SSP585" in h) and "g025" in h]  
                else:
                        hfut=[h for h in f if mem in h and ("ssp585" in h or "SSP585" in h)]                      
            elif "370" in scenstr:
                if "cesm2" in mods[m]:
                    hfut=[h for h in f if mem in h and ("ssp370" in h or "SSP370" in h) and "g025" in h]    
                else:
                    hfut=[h for h in f if mem in h and ("ssp370" in h or "SSP370" in h)]    
            elif "245" in scenstr:
                hfut=[h for h in f if mem in h and ("ssp245" in h or "SSP245" in h) and "g025" in h] 
            elif "126" in scenstr:
                hfut=[h for h in f if mem in h and ("ssp126" in h or "SSP126" in h) and not "2300" in h  and "g025" in h]    
            elif ("85" in scenstr) or ("8.5" in scenstr):
                hfut=[h for h in f if mem in h and ("rcp85" in h or "RCP85" in h or "RCP8.5" in h or "rcp8.5" in h) and "g025" in h]    
            elif ("45" in scenstr) or ("4.5" in scenstr):
                if "mpi" in mods[m]:
                    tmp=mem.split("r")
                    tmp2=tmp[1].split("i")
                    print(tmp2[0])
                    if int(tmp2[0]) < 10:
                        hfut=[h for h in f if "r00"+tmp2[0] in h and "rcp45" in h and "g025" in h]  
                    elif int(tmp2[0]) < 100:
                        hfut=[h for h in f if "r0"+tmp2[0] in h and "rcp45" in h and "g025" in h] 
                    else: 
                            hfut=[h for h in f if "r"+tmp2[0] in h and "rcp45" in h and "g025" in h] 
                else:
                    hfut=[h for h in f if mem in h and ("rcp45" in h or "RCP45" in h or "RCP4.5" in h or "rcp4.5" in h)]  
                    
            # If the ensemble contains future projection information, do calculations for it
            if hfut:
                print(hfut)
                member.append(mem)
                hfssp=hfut[0]
            
                # READ IN HISTORICAL DATA
                mytos=xr.open_dataset(moddir+hf).squeeze()
                mytos = mytos.sel(time=~mytos.get_index("time").duplicated())
                print(mytos.time)
                # Read in specified region
                mask_lon = (mytos.lon >= regbox[2]) & (mytos.lon <= regbox[3])
                mask_lat = (mytos.lat >= regbox[0]) & (mytos.lat <= regbox[1])
                hsst=mytos.where(mask_lon & mask_lat, drop=True).squeeze()

                # Exclude data of the wrong scenario (MPI RCP4.5 only)
                if "mpi" in mods[m] and "rcp45" in scenstr:
                    hsst=hsst.sel(time=slice('1850-01-01','2005-12-31'))     

                
                if not hfssp == hf:
                    # READ IN SSP DATA
                    mytos=xr.open_dataset(moddirssp+hfssp).squeeze()
                    mytos = mytos.sel(time=~mytos.get_index("time").duplicated())
                    print(mytos.time)
                    # Region of interest
                    mask_lon = (mytos.lon >= regbox[2]) & (mytos.lon <= regbox[3])
                    mask_lat = (mytos.lat >= regbox[0]) & (mytos.lat <= regbox[1])
                    ssp_sst=mytos.where(mask_lon & mask_lat, drop=True).squeeze()
            
                    hsst=xr.concat([hsst,ssp_sst],dim="time")
                    #print('hsst',hsst)
                    #print('sst_ssp coords=',ssp_sst.coords)
                    #hsst=xr.combine_by_coords([hsst,ssp_sst], join="override", combine_attrs = "drop_conflicts")
                    #print(hsst.time)
                    
                sst.append(hsst)
        sst = [da.sel(time=~da.get_index("time").duplicated()) for da in sst]            
        if len(sst) > 0:  
            # Require all time values to be identical across the ensemble
            #for e in range(len(sst)):
            #    if e > 0:
            #        sst[e]['time']=sst[0]['time']
            
            # Make xarray DataArrays if data actually exists
            ens_sst=xr.concat(sst,dim='member')
            
            # Add member information as a coordinate
            ens_sst=ens_sst.assign_coords({"member": member})
                
            # Convert calendars
            if "cesm" in mods[m] or "canesm" in mods[m] or "gfdl" in mods[m] and not "gfdl_spear" in mods[m]:
                resampled = ens_sst.resample(time="MS").mean()
                ens_sst['time']=resampled.indexes['time'].to_datetimeindex()
                        
            # Save data in netCDF file for use later
            outfile=outfiledir+var+'_'+str(regbox[0])+'-'+str(regbox[1])+'N_'+str(regbox[2])+'-'+str(regbox[3])+'E_'+mods[m]+'_'+scenstr+'.nc'
            print(outfile)

            #print("sst data")
            #print(ens_sst)
            
            ens_sst.to_netcdf(path=outfile)
            print('file saved')
            '''
            # Calculate ensemble mean
            ensmn_sst=ens_sst.mean("member")
            
            # Save ensemble mean to new netCDF file
            outfile=outfiledir+'tos_'+str(regbox[0])+'-'+str(regbox[1])+'N_'+str(regbox[2])+'-'+str(regbox[3])+'E_'+mods[m]+'_'+scenstr+'_ensmn.nc'
            print(outfile)

            ensmn_sst.to_netcdf(path=outfile)
            '''

    
