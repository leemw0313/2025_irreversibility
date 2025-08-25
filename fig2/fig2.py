import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import pandas as pd
from matplotlib.ticker import FuncFormatter

# ===== 절대 연도 기준 =====
start_year = 0
year_offset = start_year

# 폰트 경로 설정
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop1 = FontProperties(fname=font_path, size=32)  # title
font_prop2 = FontProperties(fname=font_path, size=24)  # label
font_prop3 = FontProperties(fname=font_path, size=24)  # tick/grid
font_prop4 = FontProperties(fname=font_path, size=24)  # legend

# 데이터 경로 설정
base_path = '/media/leemw/data2/yearly_data/'
experiments = ['A1p', 'A2p', 'B1p', 'B2p', 'C1p', 'C2p', 'D1p', 'D2p']
ensembles = ['01', '02', '03']
indices = ['rx5day', 'rx1day', 'r95', 'r99']
endyear_dict = {'A1p': 341, 'A2p': 341, 'B1p': 341, 'B2p': 341, 'C1p': 341, 'C2p': 341, 'D1p': 451, 'D2p': 451}

# 지역 설정
lat_range = slice(20, 50)
lon_range = slice(110, 150)

# 시계열 데이터를 저장할 딕셔너리
moving_avg_data = {index: {exp: None for exp in experiments} for index in indices}

# 각 인덱스, 실험, 앙상블에 대해 데이터를 로드하고 평균 시계열 계산
for index in indices:
    for experiment in experiments:
        ensemble_means = []
        for ensemble in ensembles:
            endyear = endyear_dict[experiment]
            file_path = f'{base_path}{index}/{index}_cdr_{experiment}_{ensemble}_0001-0{endyear}.nc'

            # time을 "연 인덱스(1부터)"로 변환
            ds = xr.open_dataset(file_path, decode_times=False)
            ds['time'] = ds['time'] // 12 + 1
            data = ds[index].sel(lat=lat_range, lon=lon_range)

            # 공간 평균을 계산하여 시계열 데이터로 변환
            spatial_mean = data.mean(dim=['lat', 'lon'])
            ensemble_means.append(spatial_mean)

        # 앙상블 평균 계산
        ensemble_mean = sum(ensemble_means) / len(ensembles)

        # 30년 이동 평균 계산 (가장자리는 NaN)
        moving_avg = ensemble_mean.rolling(time=30, center=True).mean()

        # 이동 평균 데이터 저장
        moving_avg_data[index][experiment] = moving_avg

# 실험별 색상
color_map = {
    'A1p': 'blue', 'A2p': 'blue',
    'B1p': 'green', 'B2p': 'green',
    'C1p': 'orange', 'C2p': 'orange',
    'D1p': 'red', 'D2p': 'red'
}

# 1p / 2p 실험별 라인스타일
line_style_map = {
    '1p': '-',   # 실선
    '2p': '--'   # 점선
}

# ===== 레이아웃 (2x4: 왼쪽 2x2 타임시리즈, 오른쪽 2열 막대) =====
fig = plt.figure(figsize=(30, 12))
gs = fig.add_gridspec(
    2, 4,
    width_ratios=[1.0, 1.0, 1.0, 1.0],
    height_ratios=[1, 1],
    hspace=0.40,
    wspace=0.32
)

# 왼쪽 2x2에 타임시리즈 배치할 위치 매핑
axes_positions = {
    'rx5day': (0, 0),
    'rx1day': (0, 1),
    'r95':    (1, 0),
    'r99':    (1, 1),
}

title_names = {
    'rx5day': '(a) NIMS-UKESM | Rx5day',
    'rx1day': '(b) NIMS-UKESM | Rx1day',
    'r95':    '(c) NIMS-UKESM | R95',
    'r99':    '(d) NIMS-UKESM | R99'
}

ylabels = {
    'rx5day': 'mm 5day$^{-1}$',
    'rx1day': 'mm day$^{-1}$',
    'r95': 'day',
    'r99': 'day'
}

# 눈금 표시를 절대연도로 바꾸는 포매터
def year_formatter(x, pos):
    try:
        return f"{int(x) + year_offset}"
    except Exception:
        return ""

# 타임시리즈 축 저장(레전드 수집용)
ts_axes = {}

# ===== 타임시리즈 4개 (왼쪽 2x2) =====
for index in ['rx5day', 'rx1day', 'r95', 'r99']:
    r, c = axes_positions[index]
    ax = fig.add_subplot(gs[r, c])
    ts_axes[index] = ax

    first_moving_avg_value = None

    for experiment in experiments:
        color = color_map[experiment]
        line_style = line_style_map[experiment[1:3]]
        moving_avg = moving_avg_data[index][experiment]

        ax.plot(moving_avg.time, moving_avg,
                label=experiment, color=color, linestyle=line_style)

        # 첫 유효값 기준 수평선
        if first_moving_avg_value is None:
            valid = np.where(~np.isnan(moving_avg.values))[0]
            if len(valid) > 0:
                first_moving_avg_value = float(moving_avg.values[valid[0]])
                ax.axhline(y=first_moving_avg_value, color='black', linestyle='-', linewidth=2)

    # 피크/다운 경계선
    ax.axvline(x=140.5, color='black', linestyle='--', linewidth=2)
    ax.axvline(x=265.5, color='black', linestyle='--', linewidth=2)

    # 제목/레이블/틱
    ax.set_title(title_names[index], fontsize=32, loc='left', pad=14, fontproperties=font_prop1)
    ax.set_xlabel('Time (year)', fontproperties=font_prop2)
    ax.set_ylabel(ylabels[index], fontproperties=font_prop2)
    ax.tick_params(axis='x', labelsize=20)
    ax.tick_params(axis='y', labelsize=20)

    # x축 눈금 포맷터: 절대연도
    ax.xaxis.set_major_formatter(FuncFormatter(year_formatter))

    # 스파인 두껍게
    for spine in ax.spines.values():
        spine.set_linewidth(3.0)
        spine.set_edgecolor('black')

# ===== 오른쪽 2열 전체(2x2 면적)에 막대그래프 (e) =====
rx5day = [3.2426, 0.317642, 4.26426, 0.664942, 5.72389, 0.634097, 9.475, 1.95845]
rx1day = [3.29703, 0.128132, 4.60888, 0.252203, 6.55515, 1.13457, 10.5191, 2.82254]
r95    = [4.37834, 0.832029, 6.77388, 1.44336, 8.12708, 0.740806, 12.2233, 3.50462]
r99    = [11.5016, 1.86057, 14.1348, 2.29262, 19.4525, 2.72946, 31.9535, 8.97865]
model = [
    'A \u00B11%\nyr$^{-1}$', 'A \u00B12%\nyr$^{-1}$',
    'B \u00B11%\nyr$^{-1}$', 'B \u00B12%\nyr$^{-1}$',
    'C \u00B11%\nyr$^{-1}$', 'C \u00B12%\nyr$^{-1}$',
    'D \u00B11%\nyr$^{-1}$', 'D \u00B12%\nyr$^{-1}$'
]

#model = [
#    'A \u00B11%/yr', 'A \u00B12%/yr',
#    'B \u00B11%/yr', 'B \u00B12%/yr',
#    'C \u00B11%/yr', 'C \u00B12%/yr',
#    'D \u00B11%/yr', 'D \u00B12%/yr'
#]

df = pd.DataFrame({
    'Rx5day': rx5day,
    'Rx1day': rx1day,
    'R95': r95,
    'R99': r99
}, index=model)

ax_bar = fig.add_subplot(gs[:, 2:4])

bar_width = 0.12
index_pos = np.arange(8)

ax_bar.bar(index_pos,                 df['Rx5day'], bar_width, align='edge',
           edgecolor='black', linewidth=1, alpha=1.0, color='#E69F00', label='Rx5day')
ax_bar.bar(index_pos + bar_width,     df['Rx1day'], bar_width, align='edge',
           edgecolor='black', linewidth=1, alpha=1.0, color='#D55E00', label='Rx1day')
ax_bar.bar(index_pos + 2 * bar_width, df['R95'],    bar_width, align='edge',
           edgecolor='black', linewidth=1, alpha=1.0, color='#56B4E9', label='R95')
ax_bar.bar(index_pos + 3 * bar_width, df['R99'],    bar_width, align='edge',
           edgecolor='black', linewidth=1, alpha=1.0, color='#0072B2', label='R99')

ax_bar.axhline(0, 0, 1, color='black', linestyle='solid', linewidth=1)
ax_bar.set_xticks(index_pos + 2 * bar_width)
ax_bar.set_xticklabels(model, fontproperties=font_prop3)
#ax_bar.set_xticklabels(model, fontproperties=font_prop3, rotation=30, ha='right')

# 세로 구분선
#ax_bar.axvline(0.75,  0.0, 1.0, color='black', linestyle='-', linewidth=2)
ax_bar.axvline(1.75,  0.0, 1.0, color='black', linestyle='-', linewidth=4)
#ax_bar.axvline(2.75,  0.0, 1.0, color='black', linestyle='-', linewidth=2)
ax_bar.axvline(3.75,  0.0, 1.0, color='black', linestyle='-', linewidth=4)
#ax_bar.axvline(4.75,  0.0, 1.0, color='black', linestyle='-', linewidth=2)
ax_bar.axvline(5.75,  0.0, 1.0, color='black', linestyle='-', linewidth=4)
#ax_bar.axvline(6.75,  0.0, 1.0, color='black', linestyle='-', linewidth=2)

ax_bar.tick_params(axis='y', labelsize=20)
ax_bar.set_xlabel('CO$_2$ scenario', fontsize=24, fontproperties=font_prop2)
ax_bar.xaxis.labelpad = 20
#ax_bar.xaxis.labelpad = 10
ax_bar.set_ylabel('Irreversibility(%)', fontsize=24, fontproperties=font_prop2)
ax_bar.set_title('(e) NIMS-UKESM Irreversibility', fontsize=32, loc='left', pad=14, fontproperties=font_prop1)

# 막대 subplot 스파인 두껍게
for spine in ax_bar.spines.values():
    spine.set_linewidth(3.0)
    spine.set_edgecolor('black')

# ===== 타임시리즈 통합 레전드 (1행=1p, 2행=2p) =====
# 4개 축에서 핸들/라벨 모두 수집
label_to_handle = {}
for ax in ts_axes.values():
    h, l = ax.get_legend_handles_labels()
    for hh, ll in zip(h, l):
        if ll not in label_to_handle:
            label_to_handle[ll] = hh

# 1st column + 2nd column
order_1c = ['A1p', 'A2p', 'B1p', 'B2p']
order_2c = ['C1p', 'C2p', 'D1p', 'D2p']
ordered = order_1c + order_2c

def human_label(lab: str) -> str:
    letter = lab[0]  # 'A','B','C','D'
    rate = '1' if '1p' in lab else '2'
    return f'{letter}\u00B1{rate}%/yr'

# 순서대로 핸들과 보기 좋은 라벨 구성
ordered_labels_raw   = [lab for lab in ordered if lab in label_to_handle]
ordered_handles      = [label_to_handle[lab] for lab in ordered_labels_raw]
ordered_labels_pretty = [human_label(lab) for lab in ordered_labels_raw]

lg = fig.legend(
    ordered_handles, ordered_labels_pretty,
    loc='lower center',
    bbox_to_anchor=(0.31, -0.1),  
    ncol=4,                       
    fontsize=20,
    edgecolor='black',
    prop=font_prop4,
    columnspacing=1.0, handlelength=2.0, labelspacing=0.4
)
lg.get_frame().set_linewidth(3)
lg.get_frame().set_edgecolor('black')

# ===== bar plot 레전드 (막대그래프 아래, 1x4) =====
bg = ax_bar.legend(
    loc='lower center',
    bbox_to_anchor=(0.5, -0.27),  # bar plot 하단 바깥
    fontsize=20,
    edgecolor='black',
    prop=font_prop4,
    ncol=4
)
bg.get_frame().set_linewidth(3)
bg.get_frame().set_edgecolor('black')

# 공통 tick 스타일
for ax in fig.axes:
    ax.tick_params(axis='both', length=8, width=2)

plt.tight_layout()
plt.savefig('/home/leemw/image/sci_paper/20250818/fig2/fig2.png', dpi=300, bbox_inches='tight')
plt.savefig('/home/leemw/image/sci_paper/20250818/fig2/fig2.eps', format='eps', dpi=300, bbox_inches='tight')
