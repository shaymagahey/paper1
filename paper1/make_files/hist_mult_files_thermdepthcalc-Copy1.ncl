;*****************************************************
load "$NCARG_ROOT/lib/ncarg/nclscripts/csm/gsn_code.ncl"  
load "$NCARG_ROOT/lib/ncarg/nclscripts/csm/gsn_csm.ncl"  
load "$NCARG_ROOT/lib/ncarg/nclscripts/csm/contributed.ncl"
load "$NCARG_ROOT/lib/ncarg/nclscripts/csm/shea_util.ncl"

begin

; want thermocline depth calculated from thetao for each file, then save output files and add together
;**********************************************************************
; PATHS FOR HISTORICAL DATA
; canesm: /glade/collections/cmip/CMIP6/CMIP/CCCma/CanESM5/historical/r*i1p1f1/Omon/thetao/gn/v20190429/thetao/
; cesm: /glade/collections/cmip/CMIP6/CMIP/NCAR/CESM2/historical/r*i1p1f1/Omon/thetao/gr/v20190313/ 10 members (regridded!!)
; miroc6; /glade/collections/cmip/CMIP6/CMIP/MIROC/MIROC6/historical/r*i1p1f1/Omon/thetao/gn/v20190311/thetao/ (10 members) 
; ipsl: /glade/collections/cmip/CMIP6/CMIP/IPSL/IPSL-CM6A-LR/historical/r*i1p1f1/Omon/thetao/gn/v20180803/thetao/ (10 members)
;***************************************************************************
yrs=(/"185001-185912","186001-186912","187001-187912","188001-188912","189001-189912","190001-190912","191001-191912","192001-192912","193001-193912","194001-194912","195001-195912","196001-196912","197001-197912","198001-198912","199001-199912","200001-200912","201001-201412"/) ; for miroc


;yrs=(/"185001-186012","186101-187012","187101-188012","188101-189012","189101-190012","190101-191012","191101-192012","192101-193012","193101-194012","194101-195012","195101-196012","196101-197012","197101-198012","198101-199012","199101-200012","200101-201012","201101-201412"/) ; for canesm

;yrs=(/"185001-194912","195001-201412"/) ; for ipsl
;yrs=(/"185001-189912","190001-194912","195001-199912","200001-201412"/) ; for cesm2

nyrs=dimsizes(yrs)
nyrs=nyrs(0)
; Array to hold number of time steps per file
ntimes_per_file = new(nyrs, integer)
ntime_total = 0

print("Counting total time steps...")

;/glade/collections/cmip/CMIP6/ScenarioMIP/IPSL/IPSL-CM6A-LR/ssp370/
model = "MIROC6"
cen = "MIROC"
v = "v20190311"
do y = 0, nyrs-1
    
    path = "/glade/collections/cmip/CMIP6/CMIP/"+cen+"/"+model+"/historical/" \
        + "r1i1p1f1" + "/Omon/thetao/gn/"+v+"/thetao/thetao_Omon_"+model+"_historical_" + "r1i1p1f1" + "_gn_" + yrs(y) + ".nc"
    f = addfile(path, "r")
    nt = dimsizes(f->time)
    ntimes_per_file(y) = nt
    ntime_total = ntime_total + nt
end do

n = 10
memnums = (/"1", "3", "4", "5", "6", "7", "8", "9", "10"/)
nmem = dimsizes(memnums)
;memnum=(/"4","10","11"/) ;cesm fut
print("start loop")

;nmem = 10      ; number of ensemble members
ntime = 1980    ; number of time steps
nlev = 1      ; number of vertical levels
nlat = 332     ; number of latitudes
nlon = 362 

z20 = new((/nmem, ntime_total, nlev, nlat, nlon/), double, -9999.0)
; thetao = where(ismissing(thetao), thetao@_FillValue, thetao)
do i = 0, nmem-1 ;members
    time_idx = 0
    print(i)
    mstr = memnums(i)
    print(mstr)

    do y = 0, nyrs-1 ;range(len(nyrs)) ;time
        print(yrs(y))
        mem_str = "r" + mstr + "i1p1f1"
        path = "/glade/collections/cmip/CMIP6/CMIP/"+cen+"/"+model+"/historical/" \
        + mem_str + "/Omon/thetao/gn/"+v+"/thetao/thetao_Omon_"+model+"_historical_" + mem_str + "_gn_" + yrs(y) + ".nc"
        fils = systemfunc("ls " + path)
        f = addfile(fils, "r")

        undef("thetao")
        undef("z_t")
        undef("depth")
        undef("z20_temp")
        undef("time")

        lon = f->nav_lon
        lat = f->nav_lat
        thetao = f->thetao
        time = f->time
        z_t = f->olevel

        depth = conform(thetao, z_t, 1)
        copy_VarCoords(thetao, depth)
        z20_temp = int2p_n_Wrap(thetao, depth, 20, 0, 1)
        nt = dimsizes(z20_temp(:,0,0,0))

        print("time_idx = " + time_idx)
        print("nt = " + nt)
        print("time range = " + time_idx + " to " + (time_idx + nt - 1))
        print("size of time dimension = " + dimsizes(z20(0,:,0,0,0)))

        ; Check if the time_idx + nt exceeds the dimension size
        if ((time_idx + nt - 1) .le. dimsizes(z20(i,:,0,0,0))) then
            printVarSummary(z20)
            printVarSummary(z20_temp)
            z20(i, time_idx:time_idx+nt-1, 0, :, :) = tofloat(z20_temp)
            time_idx = time_idx + nt
            print("z20 calculated, adding to output file")
        else
            ; Adjust the time range if it exceeds the available space
            available_space = dimsizes(z20(i,:,0,0,0)) - time_idx
            if (available_space .gt. 0) then
                z20(i, time_idx:time_idx+available_space-1, 0, :, :) = tofloat(z20_temp(:,0:available_space-1,:,:))
                time_idx = time_idx + available_space
            end if
        end if
    end do
end do

    ;thetao_1850_1880_E3SMv1LE.nc
fout=addfile("/glade/derecho/scratch/smagahey/ch1data/wwv_data/miroc.Z20.ncl.1850_2014.nc","c")
print(dimsizes(z20))

;z20@_FillValue = "NaN"

tmpd=dimsizes(time) ;time
dimz=dimsizes(z_t) ;lev
dimz20=dimsizes(z20) ;depth
dimlat=dimsizes(lat)
dimlon=dimsizes(lon)
;dimmem=dimsizes(member)

dimNames=(/"member","time","lev","lat","lon"/)
dimSizes=(/dimz20(0),dimz20(1),dimz20(2),dimz20(3),dimz20(4)/)
;print(dimSizes)
filedimdef(fout,dimNames,dimSizes,(/True,False,False,False,False/))

varnames=(/"Z20"/)
filevardef(fout,varnames,(/"float"/),dimNames)

print(typeof(z20))
z20 := tofloat(z20)
time := tofloat(time)
lon := tofloat(lon)
lat := tofloat(lat)

printVarSummary(z20)

;z20 := todouble(z20)

fout@title="THERMOCLINE ANALYSIS PRODUCED BY NCL"
fout->Z20=z20 ; 
fout->time=time ; error for this data type now
fout->lon=lon
fout->lat=lat
print("it's done!")

end


; ncks -v Z20,time,lat,lon E3SMv1-LE.Z20.2070_2100.nc E3SMv1-LE.Z20.2070_2100.corr.nc removes xtra dims
