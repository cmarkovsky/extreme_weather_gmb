"""
Created: Nov. 24th, 2025
By: Savanna Wolvin, s.wolvin@utah.edu


"""
#%% Global imports

import xarray as xr
import numpy as np
import glob
from tqdm import tqdm


#%% Global variables

HISTORICAL_YEARS    = list(np.arange(1961, 1990+1).astype('str'))
YEARS               = list(np.arange(1961, 2020+1).astype('str'))
MONTHS              = np.arange(1, 12+1)
ERA5_TMAX           = "/scratch/general/vast/GEOG6960_storage/era5_tmax/" 
ERA5_THRES          = "/scratch/general/vast/GEOG6960_storage/quantiles/"
ERA5_INDEX          = "/scratch/general/vast/GEOG6960_storage/temp_events/"


#%%

for mthx in MONTHS:
    mth = str(mthx).zfill(2)
    
    # Glob Heat Event Thresholds and Cold Event Thresholds
    fx_q90 = np.sort(glob.glob(f"{ERA5_THRES}era5_global_t2m_max_Q90_{mth}-??-1961-1990.nc"))
    fx_q10 = np.sort(glob.glob(f"{ERA5_THRES}era5_global_t2m_max_Q10_{mth}-??-1961-1990.nc"))
    
    q90 = xr.open_mfdataset(fx_q90, concat_dim = 'day', combine = 'nested').load()
    q10 = xr.open_mfdataset(fx_q10, concat_dim = 'day', combine = 'nested').load()
    
    for yrx in tqdm(YEARS):
        
        ds = xr.open_dataset(f"{ERA5_TMAX}era5_global_t2m_max_{yrx}-{mth}_1hrlysampling.nc")
        
        # add day coordinate for subtraction
        ds = ds.assign_coords(day = ds['valid_time'].dt.day)
        ds = ds.swap_dims({'valid_time': 'day'})
        
        # if Feb & not leap year, drop last day of quantiles
        if mthx == 2 and ds.day.size == 28:
           # Formulate temperature anomalies
           anoms_q90 = ds.t2m - q90.t2m[:28,:,:]
           anoms_q10 = ds.t2m - q10.t2m[:28,:,:]
        else:
            # Formulate temperature anomalies
            anoms_q90 = ds.t2m - q90.t2m
            anoms_q10 = ds.t2m - q10.t2m
            
        # Changing data type from float64 to float32, since ERA5 is orginially 
        # float32, float64 is completely unnecessary
        anoms_q90 = anoms_q90.astype('float32')
        anoms_q10 = anoms_q10.astype('float32')
        
        # Drop coordindate "number" - not needed
        anoms_q90 = anoms_q90.drop_vars('number')
        anoms_q10 = anoms_q10.drop_vars('number')
        
        # Swap back to valid_time coords
        anoms_q90 = anoms_q90.swap_dims({'day': 'valid_time'})
        anoms_q10 = anoms_q10.swap_dims({'day': 'valid_time'})
        
        # Add attribute
        anoms_q90 = anoms_q90.assign_attrs(units="temp_anomalies", description=
                                           "Temperature anomalies with respect to the DOY 90th quantile from 1961-1990")
        anoms_q10 = anoms_q10.assign_attrs(units="temp_anomalies", description=
                                           "Temperature anomalies with respect to the DOY 10th quantile from 1961-1990")

        # rename variable
        anoms_q90 = anoms_q90.rename('t2m_q90_anom')
        anoms_q10 = anoms_q10.rename('t2m_q10_anom')

        # Save anomalies
        anoms_q90.to_netcdf(f"{ERA5_INDEX}era5_global_t2m_max_Q90_anomalies_{yrx}-{mth}_1hrlysampling.nc")
        anoms_q10.to_netcdf(f"{ERA5_INDEX}era5_global_t2m_max_Q10_anomalies_{yrx}-{mth}_1hrlysampling.nc")
        
        # Define Events
        events_q90 = (anoms_q90 > 0).astype('int8')
        events_q10 = (anoms_q10 < 0).astype('int8')
        
        # Add attribute
        events_q90.assign_attrs(units="binary_index", description=
                                "Binary indicating temperatures above the DOY 90th quantile from 1961-1990")
        events_q10.assign_attrs(units="binary_index", description=
                                "Binary indicating temperatures below the DOY 10th quantile from 1961-1990")

        # rename variable
        events_q90 = events_q90.rename('t2m_heat_event')
        events_q10 = events_q10.rename('t2m_cold_event')

        # Save anomalies
        events_q90.to_netcdf(f"{ERA5_INDEX}era5_global_t2m_max_Q90_heat-events_{yrx}-{mth}_1hrlysampling.nc")
        events_q10.to_netcdf(f"{ERA5_INDEX}era5_global_t2m_max_Q10_cold-events_{yrx}-{mth}_1hrlysampling.nc")










