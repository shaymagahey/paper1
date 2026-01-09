;*****************************************************
load "$NCARG_ROOT/lib/ncarg/nclscripts/csm/gsn_code.ncl"  
load "$NCARG_ROOT/lib/ncarg/nclscripts/csm/gsn_csm.ncl"  
load "$NCARG_ROOT/lib/ncarg/nclscripts/csm/contributed.ncl"
load "$NCARG_ROOT/lib/ncarg/nclscripts/csm/shea_util.ncl"

begin


runnames=(/"miroc_ssp370_thetao_1850_1880"/)
;yrs=(/"085001-089912","090001-099912","100001-109912","110001-119912","120001-129912","130001-139912","140001-149912","150001-159912","160001-169912","170001-179912","180001-184912","185001-200512"/)
;yrs=(/"185001-200512"/)
;yrs=(/"200601-210012"/)
;yrs=(/"1850_1880"/)
yrs=(/"2070_2100"/)

nrun=dimsizes(runnames)
nrun=nrun(0)

nyrs=dimsizes(yrs)
nyrs=nyrs(0)

;**********************************************
; FROM ORIGINAL FILE, commented out
;do n=0,nrun-1
  ;print(runnames(n))
  ;do y=1,nyrs-2
  ;do y=0,0
  ;do y=nyrs-1,nyrs-1
    ;print(yrs(y))
    ;f=addfile("/glade/p/cesm0005/CESM-CAM5-LME/ocn/proc/tseries/monthly/TEMP/"+runnames(n)+".pop.h.TEMP."+yrs(y)+".nc","r")

    ;thetao_1850_1880_E3SMv1LE.nc
;**********************************************

f=addfile("/glade/derecho/scratch/smagahey/ch1data/miroc_ssp370_thetao_hist.nc","r")

print("reading variables")
lon=f->lon
lat=f->lat
temp=f->TEMP
time=f->time
z_t=f->lev
;member=f->member

print("conforming depth")
depth=conform(temp,z_t,2)
copy_VarCoords(temp, depth)
printVarSummary(depth)
z20=int2p_n_Wrap(temp,depth,20,0,2)
print("z20 calculated, adding to output file")
fout=addfile("/glade/derecho/scratch/smagahey/ch1data/wwv_data/miroc6.Z20.allmems."+yrs+".nc","c")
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

;z20@_FillValue = 1e+20  ; Create a double NaN
;z20 = where(z20.eq.z20@_FillValue, z20@_FillValue , z20)

printVarSummary(z20)

;z20 := todouble(z20)

fout@title="THERMOCLINE ANALYSIS PRODUCED BY NCL"
fout->Z20=z20 ; 
fout->time=time ; error for this data type now
fout->lon=lon
fout->lat=lat
print("it's done!")

delete(lon)
delete(lat)
delete(temp)
delete(z20)
delete(z_t)
delete(time)
;end do
;end do


end

; ncks -v Z20,time,lat,lon E3SMv1-LE.Z20.2070_2100.nc E3SMv1-LE.Z20.2070_2100.corr.nc removes xtra dims
