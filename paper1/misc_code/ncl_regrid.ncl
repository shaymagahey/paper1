begin
  ;--- Load data
  f  = addfile("/glade/derecho/scratch/smagahey/ch1data/wwv_data/miroc6.Z20.ncl.2015_2100.nc","r")
  data = f->Z20      ; or your variable name
  lat2d = f->lat      ; [384 x 320]
  lon2d = f->lon

  ;--- Define output grid (1x1 degree)
  nlat_new = 180
  nlon_new = 360
  lat1d_out = fspan(-89.5, 89.5, nlat_new)
  lon1d_out = fspan(0.5, 359.5, nlon_new)

  ;--- Flatten output grid
  lat_out_flat = ndtooned(conform_dims((/nlat_new,nlon_new/), lat1d_out, 0))
  lon_out_flat = ndtooned(conform_dims((/nlat_new,nlon_new/), lon1d_out, 1))

  ;--- Get dimensions
  nmem = dimsizes(data(:,0,0,0,0))
  nt   = dimsizes(data(0,:,0,0,0))
  nlev = dimsizes(data(0,0,:,0,0))

  ;--- Allocate result array
  result = new((/nmem, nt, nlev, nlat_new, nlon_new/), typeof(data), data@_FillValue)

  ;--- Loop through all slices and interpolate
  do m = 0, nmem - 1
    do t = 0, nt - 1
      do l = 0, nlev - 1
        data_slice = data(m,t,l,:,:)
        data_flat  = ndtooned(data_slice)
        lat_flat   = ndtooned(lat2d)
        lon_flat   = ndtooned(lon2d)
        lat1d = lat2d(:,0)    ; extract 1D latitude
        lon1d = lon2d(0,:)    ; extract 1D longitude
        printVarSummary(lon1d)
        ; Optional: handle fill values
        data_slice = data(m,t,l,:,:)   ; [384 x 320]

        interp_flat = linint2_points(lon1d, lat1d, data_slice, False, lon_out_flat, lat_out_flat, 0)
        result(m,t,l,:,:) = onedtond(interp_flat, (/nlat_new, nlon_new/))
      end do
    end do
  end do

  ;--- Attach metadata and write output
  result!0 = "member"
  result!1 = "time"
  result!2 = "lev"
  result!3 = "lat"
  result!4 = "lon"
  result&lat = lat1d_out
  result&lon = lon1d_out

  fout = addfile("/glade/derecho/scratch/smagahey/ch1data/wwv_data/miroc6.Z20.ncl_rg.2015_2100.nc", "c")
  fout->z20_regrid = result
end
