import xarray as xr
import pandas as pd
import numpy as np
import netCDF4 as nc
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from statannot import add_stat_annotation

# Path to the font file
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop1 = FontProperties(fname=font_path, size=24)  # 제목/레이블 등
font_prop2 = FontProperties(fname=font_path, size=16)  # 눈금/범례 등
font_prop3 = FontProperties(fname=font_path, size=6)  # 눈금/범례 등

# make experiment list e.g 'rx5day'...
exp_list1 = ['rx5day', 'rx1day']
exp_list2 = ['r95', 'r99']

def nc_to_df(exp_num, variable_name, path):
    # Open the NetCDF file
    ncfile = nc.Dataset(path)
    lats  = ncfile.variables["lat"][:]
    lons  = ncfile.variables["lon"][:]
    vals  = ncfile.variables[variable_name][:]

    # Use the actual length of the time dimension from the data
    time_length = len(vals)
    time = xr.cftime_range("0001-01", periods=time_length, freq="YS")

    ds = xr.Dataset(
        data_vars = {variable_name: (['time','lat','lon'], vals)},
        coords    = {'lon': (['lon'], lons), 'lat': (['lat'], lats), 'time': time}
    )

    # East Asia domain mean
    cropped = ds.where((ds.lat < 50) & (ds.lat > 20) & (ds.lon > 110) & (ds.lon < 150),
                       drop=True).mean(dim=['lat', 'lon'])

    # ramp windows
    up   = cropped[variable_name].isel(time=slice(0,   30))
    peak = cropped[variable_name].isel(time=slice(125, 155))
    down = cropped[variable_name].isel(time=slice(250, 280))

    # return as DataFrame with renamed columns
    df = pd.DataFrame({
        'P_Up':   up.values,
        'P_Peak': peak.values,
        'P_Down': down.values
    }).assign(exp=exp_num)
    return df

# Define paths and y-labels
path1 = [
    ('/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_access_0001-0630.nc',
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_cnrm_0001-0340.nc',
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_canesm5_0001-0440.nc',
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_miroc_0001-0642.nc',
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_noresm2_0001-0399.nc',
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_cesm2_0001-0340.nc',
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_gfdl_0001-0340.nc',
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_ukesm_0001-0700.nc',
     '/media/leemw/data2/yearly_data/rx5day/rx5day_cdr_cmip6_0001-0340.nc'),
    ('/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_access_0001-0630.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_cnrm_0001-0340.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_canesm5_0001-0440.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_miroc_0001-0642.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_noresm2_0001-0399.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_cesm2_0001-0340.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_gfdl_0001-0340.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_ukesm_0001-0700.nc',
     '/media/leemw/data2/yearly_data/rx1day/rx1day_cdr_cmip6_0001-0340.nc')
]
path2 = [
    ('/media/leemw/data2/yearly_data/r95/r95_cdr_access_0001-0630.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_cnrm_0001-0340.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_canesm5_0001-0440.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_miroc_0001-0642.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_noresm2_0001-0399.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_cesm2_0001-0340.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_gfdl_0001-0340.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_ukesm_0001-0700.nc',
     '/media/leemw/data2/yearly_data/r95/r95_cdr_cmip6_0001-0340.nc'),
    ('/media/leemw/data2/yearly_data/r99/r99_cdr_access_0001-0630.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_cnrm_0001-0340.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_canesm5_0001-0440.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_miroc_0001-0642.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_noresm2_0001-0399.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_cesm2_0001-0340.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_gfdl_0001-0340.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_ukesm_0001-0700.nc',
     '/media/leemw/data2/yearly_data/r99/r99_cdr_cmip6_0001-0340.nc')
]

y_label = ['mm 5day$^{-1}$', 'mm day$^{-1}$', 'day', 'day']
title   = ['(a) CMIP6 | Rx5day', '(b) CMIP6 | Rx1day', '(c) CMIP6 | R95', '(d) CMIP6 | R99']

# Create 2x2 subplot structure
fig, axs = plt.subplots(2, 2, figsize=(16, 10), gridspec_kw={'left': 0.1, 'right': 0.85})
fig.tight_layout()

# 모델 이름 라벨 매핑 (exp=1..9)
model_labels = {
    1: 'ACCESS', 2: 'CNRM', 3: 'CanESM5', 4: 'MIROC', 5: 'NorESM2',
    6: 'CESM2', 7: 'GFDL',  8: 'UKESM',   9: 'CMIP6'
}

# 반복
for idx, (variable_name, path, y_lbl, ttl) in enumerate(zip(exp_list1 + exp_list2, path1 + path2, y_label, title)):
    # Load data for each experiment in the current variable
    exp_data = []
    for exp_num, exp_path in enumerate(path, start=1):
        exp_df = nc_to_df(exp_num, variable_name, exp_path)
        exp_data.append(exp_df)

    # Combine dataframes and melt for plotting
    cdf = pd.concat(exp_data, ignore_index=True)
    mdf = pd.melt(cdf, id_vars=['exp'], var_name='ramp')  # ramp: P_Up, P_Peak, P_Down

    # Determine the subplot location
    ax = axs[idx // 2, idx % 2]

    # hue 순서 고정
    hue_order = ['P_Up', 'P_Peak', 'P_Down']

    # x 순서를 exp 값 순서대로 지정
    order = sorted(cdf['exp'].unique())

    sns.boxplot(
        x='exp', y='value', hue='ramp', data=mdf,
        order=order, hue_order=hue_order, linewidth=1, width=0.5, showfliers=False, ax=ax
    )

    # order가 1~9 이지만 seaborn이 범주형으로 처리하므로 xtick 위치도 0~8
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([model_labels[t] for t in order], rotation=45, fontproperties=font_prop2)

    ax.set_xlabel('', fontsize=6)
    ax.set_ylabel(y_lbl, fontsize=16, labelpad=15, fontproperties=font_prop2)
    ax.set_title(ttl, pad=10, loc='left', fontproperties=font_prop1)

    # x tick을 exp 값(1~9)에 맞춰 지정
    ticks = sorted(cdf['exp'].unique())
    #ax.set_xticks(ticks)
    #ax.set_xticklabels([model_labels[t] for t in ticks], rotation=45, fontproperties=font_prop3)

    # y tick 폰트
    ax.set_yticklabels(ax.get_yticklabels(), fontproperties=font_prop3)

    # legend (idx==1인 패널에만 표시)
    if idx == 1:
        leg = ax.legend(
            bbox_to_anchor=(1.03, 1), loc='upper left',
            borderaxespad=0, prop=font_prop2, fontsize=12,
            columnspacing=0.6, handletextpad=0.6
        )
        leg.get_frame().set_facecolor('none')
        leg.get_frame().set_edgecolor('black')
        leg.get_frame().set_linewidth(2.0)
    else:
        ax.legend().set_visible(False)

    # 통계 표기: **, *, ns만
    add_stat_annotation(
        ax, data=mdf, x="exp", y="value", hue='ramp',
        box_pairs=[
            ((1, 'P_Up'), (1, 'P_Down')), ((2, 'P_Up'), (2, 'P_Down')),
            ((3, 'P_Up'), (3, 'P_Down')), ((4, 'P_Up'), (4, 'P_Down')),
            ((5, 'P_Up'), (5, 'P_Down')), ((6, 'P_Up'), (6, 'P_Down')),
            ((7, 'P_Up'), (7, 'P_Down')), ((8, 'P_Up'), (8, 'P_Down')),
            ((9, 'P_Up'), (9, 'P_Down'))
        ],
        test='t-test_welch',
        text_format='star',
        loc='inside',
        pvalue_thresholds=[[1e-2, '**'], [0.05, '*'], [1, 'ns']],
        verbose=0
    )

# 여백 조정
plt.subplots_adjust(left=0.1, bottom=0.12, right=0.9, top=0.95, wspace=0.25, hspace=0.5)

# --- 모든 Axes 공통 스타일 적용 ---
for ax in fig.get_axes():
    # 스파인(외곽) 스타일
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
        spine.set_edgecolor('black')

    # 눈금 스타일
    ax.tick_params(axis='both', length=8, width=2, labelsize=16)

    # grid 제거
    ax.grid(False)

# 저장
plt.savefig('/home/leemw/image/sci_paper/20250818/supp4/supp4.png', dpi=150, bbox_inches='tight')
plt.savefig('/home/leemw/image/sci_paper/20250818/supp4/supp4.eps', dpi=150, bbox_inches='tight')
