import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.colors import TwoSlopeNorm
from matplotlib.font_manager import FontProperties
import matplotlib.ticker as ticker
import numpy as np
from scipy.stats import linregress
import matplotlib as mpl

# =========================
# 폰트 설정 (경로 확인)
# =========================
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop  = FontProperties(fname=font_path, size=40)  # scatter (미사용 가능)
font_prop1 = FontProperties(fname=font_path, size=40)  # 제목/주요 텍스트
font_prop2 = FontProperties(fname=font_path, size=30)  # 라벨
font_prop3 = FontProperties(fname=font_path, size=30)  # 컬러바 제목
font_prop4 = FontProperties(fname=font_path, size=20)  # 컬러바 숫자(미사용)
font_prop5 = FontProperties(fname=font_path, size=20)  # 산점도 tick
font_prop6 = FontProperties(fname=font_path, size=30)  # 산점도 라벨
font_prop7 = FontProperties(fname=font_path, size=30)  # 산점도 범례

# SVG 텍스트를 글자 상태로 유지
mpl.rcParams['svg.fonttype'] = 'none'

# =========================
# 데이터/시나리오 설정
# =========================
scenarios = ['A1p', 'B1p', 'C1p', 'D1p']
endyears = [341, 341, 341, 451]
period2_times = {
    'A1p': (58, 88),    # 59~88년 (0-based slice)
    'B1p': (72, 102),   # 73~102년
    'C1p': (110, 140),  # 111~140년
    'D1p': (250, 280)   # 251~280년
}
base_path = '/media/leemw/data2/yearly_data/sst/'

def calculate_mean_across_files(file_paths, period_slice):
    datasets = [xr.open_dataset(fp).tos.isel(time=period_slice) for fp in file_paths]
    mean_data = sum(ds.mean(dim='time') for ds in datasets) / len(datasets)
    return mean_data

# =========================
# Figure & Gridspec
# =========================
fig = plt.figure(figsize=(40, 30))

# SST 맵(2x2)
gs_sst = fig.add_gridspec(
    2, 2, top=0.80, bottom=0.50, hspace=0.1, wspace=0.1, height_ratios=[1, 1]
)
axs_sst = [
    fig.add_subplot(gs_sst[i // 2, i % 2], projection=ccrs.PlateCarree(central_longitude=180))
    for i in range(4)
]

# 산점도(1x4)
gs_scatter = fig.add_gridspec(
    1, 4, top=0.47, bottom=0.27, hspace=0.4, wspace=0.25, height_ratios=[2]
)
axs_scatter = [fig.add_subplot(gs_scatter[0, i]) for i in range(4)]

# =========================
# 1) SST 맵: period2 - period1
# =========================
titles_map = [
    '(a) NIMS-UKESM | A\u00B11%',
    '(b) NIMS-UKESM | B\u00B11%',
    '(c) NIMS-UKESM | C\u00B11%',
    '(d) NIMS-UKESM | D\u00B11%'
]
im = None

for i, (scenario, title_label) in enumerate(zip(scenarios, titles_map)):
    file_paths = [
        f'{base_path}{scenario}_01/tos_yr_{scenario}_01_0001-0{endyears[i]}.nc',
        f'{base_path}{scenario}_02/tos_yr_{scenario}_02_0001-0{endyears[i]}.nc',
        f'{base_path}{scenario}_03/tos_yr_{scenario}_03_0001-0{endyears[i]}.nc'
    ]

    # period1: 1~30년 평균
    period1 = calculate_mean_across_files(file_paths, slice(0, 30))
    # period2: 시나리오별 지정 기간 평균
    period2 = calculate_mean_across_files(file_paths, slice(*period2_times[scenario]))

    # 비가역성(irreversibility) = period2 - period1
    irreversibility = period2 - period1

    axm = axs_sst[i]
    im = axm.pcolormesh(
        irreversibility.lon, irreversibility.lat, irreversibility,
        transform=ccrs.PlateCarree(),
        cmap='coolwarm',
        norm=TwoSlopeNorm(vmin=-2.5, vcenter=0, vmax=2.5)
    )

    # 영역 제한 (경도 80~300, 위도 -30~30)
    axm.set_extent([80, 300, -30, 30], crs=ccrs.PlateCarree())

    # 해안선/경계선
    axm.add_feature(cfeature.COASTLINE)
    axm.add_feature(cfeature.BORDERS, linestyle=':')

    # 박스 그리기 (West Pacific)
    axm.plot([100, 120, 120, 100, 100], [15, 15, 0, 0, 15],
             color='black', transform=ccrs.PlateCarree(), linewidth=2)
    # 박스 그리기 (East Pacific)
    axm.plot([210, 270, 270, 210, 210], [5, 5, -5, -5, 5],
             color='black', transform=ccrs.PlateCarree(), linewidth=2)

    # 제목
    axm.set_title(title_label, loc='left', fontproperties=font_prop1, pad=20)

# 컬러바
cbar = fig.colorbar(im, ax=axs_sst, orientation='vertical', fraction=0.02, pad=0.05)
cbar.ax.set_position([0.89, 0.51, 0.02, 0.28])  # [left, bottom, width, height]
cbar.set_label('SST Difference (°C)', fontproperties=font_prop3)
cbar.ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{x:.0f}'))
for tick in cbar.ax.get_yticklabels():
    tick.set_fontproperties(FontProperties(fname=font_path, size=28))

# =========================
# 2) 산점도 + 회귀선
# =========================
models = [
    'A1p_01', 'A1p_02', 'A1p_03',
    'B1p_01', 'B1p_02', 'B1p_03',
    'C1p_01', 'C1p_02', 'C1p_03',
    'D1p_01', 'D1p_02', 'D1p_03'
]

scenario_colors = {
    'A1p': (0.4, 0.6, 1, 0.6),   # 파랑
    'B1p': (0.4, 1, 0.4, 0.6),   # 초록
    'C1p': (1, 0.6, 0.4, 0.6),   # 주황
    'D1p': (1, 0.4, 0.4, 0.6),   # 빨강
}

# 데이터 (순서 중요)
rx5day = np.array([4.34107, 3.33607, 7.45744, 4.62745, 7.55412, 7.72153, 6.63896, 6.26317, 13.8137, 14.2156, 14.0741, 15.9341])
rx1day = np.array([2.27949, 1.84802, 3.41796, 2.97351, 4.10188, 3.47235, 3.93169, 3.66326, 7.40695, 7.16182, 7.96635, 8.94543])
r95    = np.array([0.409611, 0.0941907, 0.541328, 0.565869, 0.482097, 0.568989, 0.66042, 0.419728, 0.859821, 0.959374, 0.782079, 1.1763])
r99    = np.array([0.220927, 0.109329, 0.232616, 0.243374, 0.246807, 0.201559, 0.30813, 0.212349, 0.431506, 0.499635, 0.478103, 0.58603])
sst    = np.array([0.113984, 0.264311, 0.200364, 0.228904, 0.301753, 0.170246, 0.282875, 0.332258, 0.346662, 0.640932, 0.820394, 0.665837])

variables = [rx5day, rx1day, r95, r99]
titles_scatter = [
    '(e) NIMS-UKESM | Rx5day',
    '(f) NIMS-UKESM | Rx1day',
    '(g) NIMS-UKESM | R95',
    '(h) NIMS-UKESM | R99'
]
units = ['mm 5day$^{-1}$', 'mm day$^{-1}$', 'day', 'day']

for ax, vals, title, unit in zip(axs_scatter, variables, titles_scatter, units):
    # 시나리오별 산점
    for scenario, color in scenario_colors.items():
        idx = [j for j, m in enumerate(models) if m.startswith(scenario)]
        legend_label = f"{scenario[0]}\u00B11%/yr"  # A±1%/yr 등
        ax.scatter(sst[idx], vals[idx], color=color, marker='o', s=150, label=legend_label)

    # 단일 회귀선(모든 점 대상)
    slope, intercept, r_value, p_value, std_err = linregress(sst, vals)
    ax.plot(sst, intercept + slope * sst, 'r-', label='_nolegend_')

    # 라벨/제목
    ax.set_xlabel('SST (EP - WP)', fontproperties=font_prop6)
    ax.set_ylabel(unit, fontproperties=font_prop6)
    ax.set_title(title, loc='left', pad=20, fontproperties=font_prop1)

    # 통계 텍스트
    r_txt = f'corr = {r_value:.2f}'
    p_rounded = round(p_value, 2)
    p_txt = 'p-value < 0.01' if p_rounded == 0.00 else f'p-value < {p_rounded:.2f}'
    ax.text(0.05, 0.95, r_txt, transform=ax.transAxes, va='top', fontproperties=font_prop1)
    ax.text(0.05, 0.85, p_txt, transform=ax.transAxes, va='top', fontproperties=font_prop1)

    # 축 포맷
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{x:.2f}'))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, _: f'{y:.2f}'))
    for lbl in ax.get_xticklabels() + ax.get_yticklabels():
        lbl.set_fontproperties(font_prop5)
    ax.grid(False)

# 범례(마지막 축에 배치)
leg_ax = axs_scatter[-1]
leg = leg_ax.legend(
    bbox_to_anchor=(1.03, 1.04, 0.45, 0.00), mode='expand', loc='upper left', 
    edgecolor='black', prop=font_prop7, handletextpad=0.3,  handlelength=0.6,
    borderpad=0.6
)
leg.get_frame().set_facecolor('none')
leg.get_frame().set_edgecolor('black')
leg.get_frame().set_linewidth(2.0)

# 공통 테두리, 눈금 굵기 등
for ax in fig.get_axes():
    # 컬러바 축 제외하고 스파인/틱 적용
    if ax is not cbar.ax:
        for spine in ax.spines.values():
            spine.set_linewidth(2.0)
            spine.set_edgecolor('black')
        ax.tick_params(axis='both', length=8, width=2, labelsize=32)
        ax.grid(False)

# 레이아웃/저장
plt.subplots_adjust(hspace=0.3, wspace=0.4, right=0.875)
plt.savefig('/home/leemw/image/sci_paper/20250818/fig5/fig5.png', dpi=300, bbox_inches='tight')
plt.savefig('/home/leemw/image/sci_paper/20250818/fig5/fig5.svg', dpi=300, bbox_inches='tight')
plt.close(fig)

