import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import os
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter

# =========================
# 기본 설정
# =========================
index   = ['rx5day', 'rx1day', 'r95', 'r99']
name    = ['Rx5day', 'Rx1day', 'R95', 'R99']
valend  = [300, 200, 30, 10]  # obs/mod 공통 컬러바 상한
unit    = ['mm 5day$^{-1}$', 'mm day$^{-1}$', 'day', 'day']

base_dir = '/media/leemw/data2/yearly_data/'
save_dir = '/home/leemw/image/sci_paper/20250818/supp1/'

font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop1 = FontProperties(fname=font_path, size=24)
font_prop2 = FontProperties(fname=font_path, size=20)
font_prop3 = FontProperties(fname=font_path, size=16)  # ⬅ tick 숫자 폰트로 사용

def smart_format(x, pos):
    # 값이 정수이면 소수점 없이, 아니면 소수 첫째 자리까지
    if np.isclose(x, int(x)):
        return f"{int(x)}"
    else:
        return f"{x:.1f}"

# 3행(차이) 컬러바 범위 직접 지정 (지수 순서: rx5day, rx1day, r95, r99)
diff_vmin = [-50, -30, -5, -2]
diff_vmax = [ 50,  30,  5,  2]

def normalize_lon(da):
    if (da.lon > 180).any():
        da = da.assign_coords(lon=((da.lon + 180) % 360) - 180).sortby('lon')
    return da

# 자료 읽기 및 평균
obs_dict, mod_dict, diff_dict = {}, {}, {}
for v, ind in enumerate(index):
    mod_file = os.path.join(base_dir, f'{ind}/{ind}_cdr_D1p_0001-0451.nc')
    obs_file = os.path.join(base_dir, f'obs/{ind}_obs_1970-2021.nc')

    mod_ds = xr.open_dataset(mod_file, decode_times=False)
    obs_ds = xr.open_dataset(obs_file, decode_times=False)

    mod = mod_ds[ind].isel(time=slice(14, 44)).mean(dim='time')   # t=15~55
    obs = obs_ds['pr'].isel(time=slice(21, 51)).mean(dim='time')  # t=22~51

    mod_ds.close(); obs_ds.close()

    mod = normalize_lon(mod)
    obs = normalize_lon(obs)
    diff = (mod - obs)  # NIMS-UKESM − ERA5

    mod_dict[ind]  = mod
    obs_dict[ind]  = obs
    diff_dict[ind] = diff

# =========================
# 플롯 (3행×4열) — 행 간 간격 줄이기 위해 GridSpec 사용
# =========================
fig = plt.figure(figsize=(22, 13))
gs = fig.add_gridspec(3, 4, hspace=0.02, wspace=0.12)  # ⬅ 행 간격(높이) 좁게

row1_labels = ['(a)', '(b)', '(c)', '(d)']
row2_labels = ['(e)', '(f)', '(g)', '(h)']
row3_labels = ['(i)', '(j)', '(k)', '(l)']
row3_ops    = ['(a)-(e)', '(b)-(f)', '(c)-(g)', '(d)-(h)']

extent = [80, 180, 10, 60]

def draw_panel(ax, data, vmin, vmax, cmap, label, unit_txt, add_rect=True, cbar_pad=0.015):
    im = ax.imshow(data, cmap=cmap, transform=ccrs.PlateCarree(),
                   vmin=vmin, vmax=vmax, origin='lower')
    ax.set_extent(extent, crs=ccrs.PlateCarree())
    ax.coastlines()
    ax.add_feature(cfeature.BORDERS, linestyle=':')
    if add_rect:
        rect = Rectangle((110, 20), 40, 30, linewidth=2,
                         edgecolor='black', facecolor='none',
                         transform=ccrs.PlateCarree())
        ax.add_patch(rect)

    # 컬러바 생성 + 눈금 (10개)
    ticks = np.linspace(vmin, vmax, 11)
    cbar = plt.colorbar(im, ax=ax, orientation='horizontal', pad=cbar_pad, aspect=30, ticks=ticks)

    # ★ 모든 그림에 smart_format 적용 + tick 폰트 font_prop3 적용
    cbar.ax.xaxis.set_major_formatter(FuncFormatter(smart_format))
    for lbl in cbar.ax.get_xticklabels():
        lbl.set_fontproperties(font_prop3)

    # 라벨 폰트도 font_prop3로
    cbar.set_label(unit_txt, fontproperties=font_prop3)

    # 제목
    ax.set_title(label, loc='left', fontproperties=font_prop1, pad=10)

# ===== 1행: NIMS-UKESM =====
for j, ind in enumerate(index):
    ax = fig.add_subplot(gs[0, j], projection=ccrs.PlateCarree(180))
    title = f"{row1_labels[j]} NIMS-UKESM | {name[j]}"
    draw_panel(ax, mod_dict[ind], vmin=0, vmax=valend[j], cmap='Reds',
               label=title, unit_txt=unit[j], cbar_pad=0.012)

# ===== 2행: ERA5 =====
for j, ind in enumerate(index):
    ax = fig.add_subplot(gs[1, j], projection=ccrs.PlateCarree(180))
    title = f"{row2_labels[j]} ERA5 | {name[j]}"
    draw_panel(ax, obs_dict[ind], vmin=0, vmax=valend[j], cmap='Reds',
               label=title, unit_txt=unit[j], cbar_pad=0.012)

# ===== 3행: (1행 − 2행) — 동일 포맷(스마트/폰트) 적용
for j, ind in enumerate(index):
    ax = fig.add_subplot(gs[2, j], projection=ccrs.PlateCarree(180))
    vmin, vmax = diff_vmin[j], diff_vmax[j]
    title = f"{row3_labels[j]} {row3_ops[j]}"
    draw_panel(ax, diff_dict[ind], vmin=vmin, vmax=vmax, cmap='RdBu_r',
               label=title, unit_txt=unit[j], cbar_pad=0.010)

os.makedirs(save_dir, exist_ok=True)
plt.savefig(os.path.join(save_dir, 'supp1.png'), bbox_inches='tight', dpi=300)
plt.close(fig)
