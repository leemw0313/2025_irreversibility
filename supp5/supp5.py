import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
import numpy as np

# 파일 경로 및 폰트 설정
file_paths = {
    'A1p': '/media/leemw/data3/moist/A1p/jja_moist_A1p.nc',
    'B1p': '/media/leemw/data3/moist/B1p/jja_moist_B1p.nc',
    'C1p': '/media/leemw/data3/moist/C1p/jja_moist_C1p.nc',
    'D1p': '/media/leemw/data3/moist/D1p/jja_moist_D1p.nc'
}
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop1 = FontProperties(fname=font_path, size=30)
font_prop2 = FontProperties(fname=font_path, size=24) # unit
font_prop3 = FontProperties(fname=font_path, size=24)

# 컬러바 설정
vmin, vmax = -4, 4
levels = 20
ticks = [-4, -3, -2, -1, 0, 1, 2, 3, 4]

# 4x4 subplot 생성
fig, axs = plt.subplots(4, 4, figsize=(20, 22), subplot_kw={'projection': ccrs.PlateCarree()})
plt.subplots_adjust(hspace=-0.6, wspace=0.1, right=0.88)

col_titles = [r'$\Delta$ P-E', r'$\Delta$ Thdy', r'$\Delta$ Dy', r'$\Delta$ Eddy']
row_labels = ['A1p', 'B1p', 'C1p', 'D1p']
row_scenarios = ['A\u00B11% | ', 'B\u00B11% | ', 'C\u00B11% | ', 'D\u00B11% | ']

def get_subplot_title(row, col):
    letters = ['(a)', '(b)', '(c)', '(d)', '(e)', '(f)', '(g)', '(h)', 
               '(i)', '(j)', '(k)', '(l)', '(m)', '(n)', '(o)', '(p)']
    return f"{letters[row * 4 + col]} {row_scenarios[row]} {col_titles[col]}"

for row in range(4):
    file_path = file_paths[row_labels[row]]
    data = xr.open_dataset(file_path)

    # 변수 추출
    pr = data['pr'].sel(lon=slice(60, 180), lat=slice(-20, 60))
    th = data['th'].sel(lon=slice(60, 180), lat=slice(-20, 60))
    mcd = data['mcd'].sel(lon=slice(60, 180), lat=slice(-20, 60))
    eddy = data['eddy'].sel(lon=slice(60, 180), lat=slice(-20, 60))
    mfu = data['mfu'].sel(lon=slice(60, 180), lat=slice(-20, 60))
    mfv = data['mfv'].sel(lon=slice(60, 180), lat=slice(-20, 60))

    # 벡터 필드 축소
    mfu_reduced = mfu[::5, ::5]
    mfv_reduced = mfv[::5, ::5]
    lons_reduced = mfu_reduced.lon
    lats_reduced = mfu_reduced.lat

    variables = [pr, th, mcd, eddy]

    for col in range(4):
        ax = axs[row, col]
        var = variables[col]

        # 등치선 플롯
        im = var.plot.contourf(ax=ax, cmap='bwr', levels=levels,
                               vmin=vmin, vmax=vmax, add_colorbar=False,
                               extend='neither', transform=ccrs.PlateCarree())

        ax.set_title(get_subplot_title(row, col), loc='left', fontproperties=font_prop1, pad=15)
        ax.coastlines()
        ax.set_extent([60, 180, -20, 60], crs=ccrs.PlateCarree())

        # 벡터 플롯
        Q = ax.quiver(lons_reduced, lats_reduced, mfu_reduced, mfv_reduced,
                      transform=ccrs.PlateCarree(), scale=700, color='g', width=0.008)

        # 관심 영역 박스 추가
        rect = Rectangle((110, 20), 40, 30, linewidth=2, edgecolor='black',
                         facecolor='none', transform=ccrs.PlateCarree())
        ax.add_patch(rect)

# 공통 컬러바 추가 (아래에 위치)
cbar_ax = fig.add_axes([0.20, 0.2, 0.6, 0.02])  # [left, bottom, width, height]
cbar = plt.colorbar(im, cax=cbar_ax, orientation='horizontal', ticks=ticks)
cbar.ax.set_xticklabels([f'{tick:.0f}' for tick in ticks], fontproperties=font_prop2)

# 라벨을 오른쪽에 추가 (텍스트로 직접)
cbar_ax.text(1.02, 0.5, 'mm day$^{-1}$', va='center', ha='left',
             transform=cbar_ax.transAxes, fontproperties=font_prop2)

# === 1. 마지막 subplot (4행4열) 기준 위치 계산 ===
last_ax = axs[3, 3]
bbox = last_ax.get_position()

legend_left = bbox.x1 + 0.005           
legend_bottom = bbox.y0 + 0.00        
#legend_width = 0.085
legend_width = 0.10
legend_height = 0.025

# === 2. 기준 벡터 전용 axes 생성 ===
legend_ax = fig.add_axes([legend_left, legend_bottom, legend_width, legend_height])
legend_ax.set_axis_off()

# === 3. 더미 벡터 데이터 생성 ===
legend_u = np.array([[0]])
legend_v = np.array([[0]])
legend_x = np.array([[0]])
legend_y = np.array([[0]])

Q_legend = legend_ax.quiver(legend_x, legend_y, legend_u, legend_v, color='g', scale=700, width=0.012)
Q_legend.set_visible(False)  # 실제 화살표 숨기기
# === 4. 기준 벡터 키 추가 ===
k=legend_ax.quiverkey(Q_legend, X=0.2, Y=0.5, U=100,
                      label='100 m s$^{-1}$', labelpos='E',
                      fontproperties=font_prop3)
k.text.set_clip_on(False)
# === 5. 사각형 박스 추가 ===
box = Rectangle((0, 0), 1.0, 1, transform=legend_ax.transAxes,
                linewidth=1.5, edgecolor='black', facecolor='none')
legend_ax.add_patch(box)

for ax in fig.get_axes():
    # 축이 꺼진 보조 Axes(legend_ax 등)는 건너뛰기
    if not ax.axison:
        continue

    # 스파인(바깥 박스) 굵기/색상
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
        spine.set_edgecolor('black')

    # 틱(길이/두께/글자 크기)
    ax.tick_params(axis='both', length=8, width=2, labelsize=32)

    # 그리드 제거
    ax.grid(False)

# 컬러바 축 테두리/틱도 맞춰주고 싶다면 (선택)
cbar.outline.set_linewidth(2.0)
cbar.outline.set_edgecolor('black')
cbar.ax.tick_params(length=8, width=2, labelsize=24)
# 저장
plt.savefig('/home/leemw/image/sci_paper/20250818/supp5/supp5.png',
            bbox_inches='tight', dpi=300)
plt.savefig('/home/leemw/image/sci_paper/20250818/supp5/supp5.eps',
            bbox_inches='tight', dpi=300)
plt.close()
