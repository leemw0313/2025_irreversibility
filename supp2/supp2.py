import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import os
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle  # Import Rectangle from matplotlib

# Variables as given in your script
index   = ['rx5day', 'rx1day', 'r95', 'r99']
name    = ['Rx5day', 'Rx1day', 'R95', 'R99']
valend  = [300, 200, 30, 10]  # Adjusted for better scaling
unit    = ['mm 5day$^{-1}$', 'mm day$^{-1}$', 'day', 'day']

# Directory paths (Modify these as per your file structure)
base_dir = '/media/leemw/data2/yearly_data/'
save_dir = '/home/leemw/image/sci_paper/20250818/supp2/'  # Change this directory to where you want to save the plot

font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop1 = FontProperties(fname=font_path, size=18)
font_prop2 = FontProperties(fname=font_path, size=14)

# Loop over the variables for rx5day, rx1day, r95, r99
for v in range(4):
    ind = index[v]
    
    # Open model and observation NetCDF files using xarray with decode_times=False
    mod_file = os.path.join(base_dir, f'{ind}/{ind}_cdr_D1p_0001-0451.nc')
    obs_file = os.path.join(base_dir, f'obs/{ind}_obs_1970-2021.nc')
    
    mod_data = xr.open_dataset(mod_file, decode_times=False)
    obs_data = xr.open_dataset(obs_file, decode_times=False)
    
    # Dynamically define variables for mod and obs
    globals()[f'{ind}_mod'] = mod_data[ind].isel(time=slice(14, 44)).mean(dim='time')  # t=15 to t=55 -> 0-based index, so 14:44
    globals()[f'{ind}_obs'] = obs_data['pr'].isel(time=slice(21, 51)).mean(dim='time')  # t=22 to t=51 -> 0-based index, so 21:51
    
    # Close datasets after use
    mod_data.close()
    obs_data.close()

# Now creating a single figure with 8 subplots (2x4)
fig = plt.figure(figsize=(20, 10))  # Create the figure
plt.subplots_adjust(hspace=-0.4, wspace=0.1)  # Reduce hspace to make rows closer
# Creating list of all mod and obs variables in the order to be plotted
all_data = [rx5day_obs, rx5day_mod, rx1day_obs, rx1day_mod, r95_obs, r95_mod, r99_obs, r99_mod]

# Titles for each subplot
titles = [
    '(a) ERA5 | Rx5day', '(b) NIMS | Rx5day',
    '(c) ERA5 | Rx1day', '(d) NIMS | Rx1day',
    '(e) ERA5 | R95', '(f) NIMS | R95',
    '(g) ERA5 | R99', '(h) NIMS | R99'
]

# Loop to add subplots
for i, data in enumerate(all_data):
    # 경도 변환 (0 ~ 360 → -180 ~ 180)
    if (data.lon > 180).any():
        data['lon'] = (data['lon'] + 180) % 360 - 180
        data = data.sortby('lon')  # 경도를 정렬하여 매핑 오류 방지
    # Create a subplot for each dataset
    ax = fig.add_subplot(2, 4, i + 1, projection=ccrs.PlateCarree(180))  # 2x4 grid; subplot indexing starts at 1
    ax.set_extent([80, 180, 10, 60], crs=ccrs.PlateCarree())    
    # Determine the correct min/max values for color scaling
    vmin = 0
    vmax = valend[i//2]  # Use same valend for both obs and mod of each variable
    
    # Generate 10 equally spaced ticks between vmin and vmax
    ticks = np.linspace(vmin, vmax, 11)  # 10 tick marks for the colorbar
    
    # Plot the data using imshow with white-to-red colormap
    im = ax.imshow(data, cmap='Reds', transform=ccrs.PlateCarree(), vmin=vmin, vmax=vmax, origin='lower')
    
    # Add colorbar with customized ticks
    cbar = plt.colorbar(im, ax=ax, orientation='horizontal', pad=0.02, aspect=30, ticks=ticks)

    cbar.ax.set_xticklabels([f'{tick:.0f}' for tick in ticks], fontproperties=font_prop2)
    # Set the fixed tick locations
    cbar.set_ticks(ticks)
    
    # Add unit to colorbar label
    cbar.set_label(unit[i//2], fontproperties=font_prop2)
    
    # Add title
    ax.set_title(titles[i], loc='left', fontproperties=font_prop1)
    
    # Add coastlines and borders
    ax.coastlines()
    ax.add_feature(cfeature.BORDERS, linestyle=':')
    rect = Rectangle((110, 20), 40, 30, linewidth=2, edgecolor='black', facecolor='none', transform=ccrs.PlateCarree())
    ax.add_patch(rect)
# Save the full figure with all subplots as a single image
plt.savefig(os.path.join(save_dir, 'supp2.png'),bbox_inches='tight', dpi=300)
