import xarray as xr
import pandas as pd
import numpy as np
import netCDF4 as nc
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import matplotlib.ticker as ticker

area = ['ea']
lon1 = [110]
lon2 = [150]
lat1 = [20]
lat2 = [50]
ssn  = ['jja']
num  = [8100]
end  = [14]
ind  = [1]

# Font 설정
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop1 = FontProperties(fname=font_path, size=32) # title
font_prop2 = FontProperties(fname=font_path, size=20) # label
font_prop3 = FontProperties(fname=font_path, size=16) # legend

def adjust_longitude(lon):
    return (lon + 180) % 360 - 180

def nc_to_df(lat1, lat2, lon1, lon2, path, exp_period, end, ind):
    ncfile = nc.Dataset(path)
    lats = ncfile.variables["lat"][:]
    lons = ncfile.variables["lon"][:]
    lons = adjust_longitude(lons)

    actual_time_len = len(ncfile.variables["time"][:])
    if exp_period != actual_time_len:
        print(f"Warning: Expected time length {exp_period} does not match actual time length {actual_time_len}. Adjusting...")
        exp_period = actual_time_len

    time = xr.cftime_range("0001-01", periods=exp_period, freq="D")
    pr = ncfile.variables['pr']
    data_vars = {'pr':(['time', 'lat', 'lon'], pr)}
    coords = {'lon': (['lon'], lons),
              'lat': (['lat'], lats),
              'time': time}
    ds = xr.Dataset(data_vars=data_vars, coords=coords)
    
    lon1 = adjust_longitude(lon1)
    lon2 = adjust_longitude(lon2)
    
    df = ds.where((ds.lat < lat2) & (ds.lat > lat1) & (ds.lon > lon1) & (ds.lon < lon2), drop=True).mean(dim=['lat', 'lon']).to_dataframe().reset_index()
    
    df['pr_group'] = pd.cut(df['pr'], bins=np.arange(1, end, ind), right=False, include_lowest=True)
    df['pr_group_mid'] = df['pr_group'].apply(lambda x: x.mid)  # 중간 값을 사용
    return df

def calculate_differences(df1, df2):
    count_df1 = df1.groupby('pr_group').size().reset_index(name='count_p1')
    count_df2 = df2.groupby('pr_group').size().reset_index(name='count_p3')
    
    merged = pd.merge(count_df1, count_df2, on='pr_group', how='outer').fillna(0)
    merged['difference'] = ((merged['count_p3'] - merged['count_p1']) / merged['count_p1'].replace({0: np.nan})) * 100
    merged['difference'] = merged['difference'].fillna(0)
    
    merged['pr_group_mid'] = merged['pr_group'].apply(lambda x: x.mid)
    return merged

# 분석 수행
for i, a in enumerate(area):
    exp1_path = f'/media/leemw/data2/pdf_data/{ssn[i]}/pdf_{ssn[i]}_p1.nc'
    exp5_path = f'/media/leemw/data2/pdf_data/{ssn[i]}/pdf_{ssn[i]}_D1p_p3.nc'

    exp1_df = nc_to_df(lat1[i], lat2[i], lon1[i], lon2[i], exp1_path, num[i], end[i], ind[i])
    exp5_df = nc_to_df(lat1[i], lat2[i], lon1[i], lon2[i], exp5_path, num[i], end[i], ind[i])
    
    diff_by_group = calculate_differences(exp1_df, exp5_df)
    
    sns.set(style="white")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    # 첫 번째 히스토그램을 막대그래프로 생성
    sns.histplot(data=exp1_df, x='pr', color='black', edgecolor='black', linewidth=1.5, label='P_Up', bins=np.arange(1, end[i], ind[i]), alpha=0.2, ax=ax1)
    sns.histplot(data=exp5_df, x='pr', color='red', edgecolor='red', linewidth=1.5, label='P_Down', bins=np.arange(1, end[i], ind[i]), alpha=0.2, ax=ax1)
    
    ax1.set_xlabel('mm day$^{-1}$', loc='right', fontproperties=font_prop2)
    ax1.set_ylabel('day', fontproperties=font_prop2)
    ax1.set_title(f'(a) JJA Precipitation', loc='left', size=15, pad=10, fontproperties=font_prop1)
#    ax1.tick_params(axis='both', which='major', labelsize=12)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{x:.0f}'))
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, _: f'{y:.0f}'))
    plt.setp(ax1.get_xticklabels(), fontproperties=font_prop2)
    plt.setp(ax1.get_yticklabels(), fontproperties=font_prop2)

    # 양수, 음수 값에 따라 각각 다른 색상으로 히스토그램을 그리기 위해 데이터 분리
    diff_positive = diff_by_group[diff_by_group['difference'] > 0]
    diff_negative = diff_by_group[diff_by_group['difference'] <= 0]

    # 양수와 음수 각각에 대해 histplot으로 시각화
    sns.histplot(data=diff_positive, x='pr_group_mid', weights='difference', color='red', edgecolor='red',
                 linewidth=1.5, label='Positive Difference', bins=len(diff_by_group), alpha=0.2, ax=ax2)

    sns.histplot(data=diff_negative, x='pr_group_mid', weights='difference', color='blue', edgecolor='blue',
                 linewidth=1.5, label='Negative Difference', bins=len(diff_by_group), alpha=0.2, ax=ax2)

    ax2.set_xlabel('mm day$^{-1}$', color='black', loc='right', fontproperties=font_prop2)
    ax2.set_ylabel('Irreversibility (%)', fontproperties=font_prop2)
    ax2.set_title(f'(b) (Down - Up)/Up', loc='left', size=15, pad=10, fontproperties=font_prop1)
#    ax2.tick_params(axis='both', which='major', labelsize=12)
    ax2.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{x:.0f}'))
    ax2.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, _: f'{y:.0f}'))
    plt.axhline(0, color='black', linestyle='solid', linewidth=1)
    plt.setp(ax2.get_xticklabels(), fontproperties=font_prop2)
    plt.setp(ax2.get_yticklabels(), fontproperties=font_prop2)

    # 범례 설정
    lines_1, labels_1 = ax1.get_legend_handles_labels()
    legend = ax1.legend(lines_1, labels_1, loc='upper right', bbox_to_anchor=(0.95, 0.95), borderaxespad=0., prop=font_prop3)
    legend.get_frame().set_edgecolor('black')
    legend.get_frame().set_linewidth(2.0)      

    for ax in [ax1, ax2]:
        # 바깥 박스(스파인) 선 굵기/색상
        for spine in ax.spines.values():
            spine.set_linewidth(2.0)
            spine.set_edgecolor('black')

        # tick 크기 (길이, 두께)
#        ax.tick_params(axis='both', which='both', length=8, width=2, labelsize=16)

        # grid 완전히 제거
#        ax.grid(False)

    plt.subplots_adjust(wspace=0.2)
    plt.savefig(f'/home/leemw/image/sci_paper/20250818/fig3/fig3.png', bbox_inches='tight', dpi=300)
    plt.savefig('/home/leemw/image/sci_paper/20250818/fig3/fig3.svg', dpi=300, bbox_inches='tight')
