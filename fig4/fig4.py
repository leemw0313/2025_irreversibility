import xarray as xr
import pandas as pd
import numpy as np
import netCDF4 as nc
import seaborn as sns
import matplotlib.pyplot as plt
from statannot import add_stat_annotation
from matplotlib.gridspec import GridSpec
from matplotlib.font_manager import FontProperties

# make experiment list e.g 'rx5day'...
exp_list = ['rx5day', 'rx1day', 'r95', 'r99']

# Path to the font file
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop1 = FontProperties(fname=font_path, size=18)
font_prop2 = FontProperties(fname=font_path, size=16)

def nc_to_df(variable_name, path, exp_period, exp_num):
    # ncfile to xarray dataset 
    ncfile = nc.Dataset(path)
    lats = ncfile.variables["lat"][:]
    lons = ncfile.variables["lon"][:]
    time = xr.cftime_range("0001-01", periods=exp_period, freq="YS")
    pr = ncfile.variables[variable_name][:]
    data_vars = {variable_name: (['time', 'lat', 'lon'], pr)}
    coords = {'lon': (['lon'], lons),
              'lat': (['lat'], lats),
              'time': time}
    ds = xr.Dataset(data_vars=data_vars, 
                    coords=coords)
    # select region
    cropped_ds = ds.where((ds.lat < 50) & (ds.lat > 20) & (ds.lon > 110) & (ds.lon < 150), drop=True).mean(dim=['lat', 'lon'])
    # ramp up 
    up = cropped_ds[variable_name].isel(time=slice(0, 30))
    # ramp peak 
    peak = cropped_ds[variable_name].isel(time=slice(125, 155))
    # ramp down 
    down = cropped_ds[variable_name].isel(time=slice(250, 280))
    # assign experiment number
    df = pd.DataFrame({'P_Up': up, 'P_Peak': peak, 'P_Down': down}).assign(exp=exp_num)
    return df

# Define paths and y-labels
paths = [
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_cmip6_0001-0340.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_cmip6_0001-0340.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_cmip6_0001-0340.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_cmip6_0001-0340.nc'
]

y_labels = ['mm 5day$^{-1}$', 'mm day$^{-1}$', 'day', 'day']
titles   = ['(a) CMIP6 | Rx5day', '(b) CMIP6 | Rx1day', '(c) CMIP6 | R95', '(d) CMIP6 | R99']

# Create GridSpec layout
fig = plt.figure(figsize=(10, 12))
gs = GridSpec(3, 3, width_ratios=[1, 1, 1], height_ratios=[1, 1, 1])

# Process each variable and plot
for idx, (variable_name, exp1_path, y_label, title) in enumerate(zip(exp_list, paths, y_labels, titles)):
    exp1_df = nc_to_df(variable_name, exp1_path, 340, exp_num=1)
    
    # Combine dataframes and melt for plotting
    mdf = pd.melt(exp1_df, id_vars=['exp'], var_name=['ramp'])
    
    # Determine subplot indices and adjust to swap rx1day and r95
    if idx == 1:  # rx1day
        row, col = 0, 1  # Move rx1day to the first column in the second row
    elif idx == 2:  # r95
        row, col = 1, 0  # Move r95 to the second column in the first row
    else:
        row, col = divmod(idx, 2)
        
    ax = fig.add_subplot(gs[row, col])
    
    sns.boxplot(x='exp', y='value', hue='ramp', data=mdf, linewidth=1, width=0.5, showfliers=False, ax=ax)
    ax.set_xlabel('', fontsize=14)     
    ax.set_ylabel(y_label, fontsize=14, labelpad=5, fontproperties=font_prop2)
    ax.set_title(title, fontsize=18, pad=10, loc='left', fontproperties=font_prop1)
    ax.set_yticklabels(ax.get_yticklabels(), fontproperties=font_prop2)  # Change font for y-axis tick labels
    ax.set_xticks([])  # Remove x-ticks
    
    # Add legend only to the last subplot
#    if idx == len(exp_list) - 3:
#        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', borderaxespad=0, edgecolor='black')
#    else:
#        ax.legend().set_visible(False)
 
    if idx == len(exp_list) - 3:
        leg = ax.legend(
            bbox_to_anchor=(1.05, 1),
            loc='upper left',
            borderaxespad=0,
            edgecolor='black',
            fontsize=12
        )
        leg.get_frame().set_facecolor('none')   # 내부 색 투명
        leg.get_frame().set_edgecolor('black')  # 테두리 색
        leg.get_frame().set_linewidth(2.0)      # 테두리 굵기
    else:
        ax.legend().set_visible(False)

    add_stat_annotation(ax, data=mdf, x="exp", y="value", hue='ramp',
                        box_pairs=[((1, 'P_Up'), (1, 'P_Down'))],
                        test='t-test_welch', text_format='star', loc='inside',
                        pvalue_thresholds=[[1e-2, '**'], [0.05, '*'], [1, 'ns']])

# Bar plot data
rx5day = [3.66626]
rx1day = [5.18663]
r95 = [6.31432]
r99 = [15.7591]
model = ['CMIP6']
df = pd.DataFrame({'Rx5day' : rx5day, 'Rx1day' : rx1day, 'R95' : r95, 'R99' : r99}, index = model)

# Add bar plot to the layout at the middle height
ax_bar = fig.add_subplot(gs[1, 2])
bar_width = 0.03  # Reduce bar width
index = np.arange(1)

#b1 = ax_bar.bar(0, df['Rx5day'], bar_width, edgecolor='black', linewidth=1, alpha=0.5, color='lightcoral', label='Rx5day')
#b2 = ax_bar.bar(0.05, df['Rx1day'], bar_width, edgecolor='black', linewidth=1, alpha=0.5, color='red', label='Rx1day')
#b3 = ax_bar.bar(0.1, df['R95'], bar_width, edgecolor='black', linewidth=1, alpha=0.5, color='royalblue', label='R95')
#b4 = ax_bar.bar(0.15, df['R99'], bar_width, edgecolor='black', linewidth=1, alpha=0.5, color='blue', label='R99')
b1 = plt.bar(0, df['Rx5day'], bar_width, align='edge', edgecolor='black', linewidth=1, alpha=1.0, color='#E69F00', label='Rx5day')
b2 = plt.bar(0.05, df['Rx1day'], bar_width, align='edge', edgecolor='black', linewidth=1, alpha=1.0, color='#D55E00', label='Rx1day')
b3 = plt.bar(0.1, df['R95'], bar_width, align='edge', edgecolor='black', linewidth=1, alpha=1.0, color='#56B4E9', label='R95')
b4 = plt.bar(0.15, df['R99'], bar_width, align='edge', edgecolor='black', linewidth=1, alpha=1.0, color='#0072B2', label='R99')

ax_bar.set_title('(e) Irreversibility', fontsize=18, pad=10, loc='left', fontproperties=font_prop1)
ax_bar.set_ylabel('Irreversibility (%)', fontsize=14, labelpad=5, fontproperties=font_prop2)  # Reduce labelpad value
#ax_bar.set_xlabel('CMIP6 Mean', fontsize=14, labelpad=5, fontproperties=font_prop2)
ax_bar.set_xticks([])  # Remove x-ticks
#ax_bar.legend()
leg = ax_bar.legend(fontsize=12)
leg.get_frame().set_facecolor('none')   # 내부 색 투명
leg.get_frame().set_edgecolor('black')  # 테두리 색
leg.get_frame().set_linewidth(2.0)      # 테두리 굵기

for ax in fig.get_axes():
    # 바깥 박스(스파인) 선 굵기/색상
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
        spine.set_edgecolor('black')

    # tick 길이/두께/라벨 크기
    ax.tick_params(axis='both', length=8, width=2, labelsize=16)

    # grid 제거
    ax.grid(False)

# Adjust the spacing manually
plt.subplots_adjust(left=0.05, bottom=0.1, right=0.95, top=0.9, wspace=0.4, hspace=0.2)
plt.savefig('/home/leemw/image/sci_paper/20250818/fig4/fig4.png', dpi=300, bbox_inches='tight')
plt.savefig('/home/leemw/image/sci_paper/20250818/fig4/fig4.svg', dpi=300, bbox_inches='tight')
