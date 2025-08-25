import xarray as xr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import netCDF4 as nc
from matplotlib import ticker
from matplotlib.font_manager import FontProperties
# from statannot import add_stat_annotation  # 사용하지 않음
import re
from scipy.stats import ttest_ind

# =========================
# 폰트
# =========================
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_title = FontProperties(fname=font_path, size=28)
font_label = FontProperties(fname=font_path, size=20)
font_tick  = FontProperties(fname=font_path, size=12)
font_leg   = FontProperties(fname=font_path, size=18)

# =========================
# 시나리오 기간
# =========================
UP_YEARS = (1, 30)
DOWN_YEARS = {
    'A': (59, 88),
    'B': (73, 102),
    'C': (111, 140),
    'D': (251, 280),
}
PEAK_YEARS = {
    'A': (30, 59),
    'B': (37, 66),
    'C': (56, 85),
    'D': (126, 155),
}
ENDYEAR = {'A': 341, 'B': 341, 'C': 341, 'D': 451}

# =========================
# 경로 포맷
# =========================
BASE = '/media/leemw/data2/yearly_data'
def nc_path(varname: str, scen: str, rate: int) -> str:
    end = ENDYEAR[scen]
    return f"{BASE}/{varname}/{varname}_cdr_{scen}{rate}p_0001-0{end}.nc"

def inclusive_1based_to_slice(a_inclusive: int, b_inclusive: int) -> slice:
    return slice(a_inclusive - 1, b_inclusive)

def scenario_df(varname: str, scen: str, rate: int) -> pd.DataFrame:
    path = nc_path(varname, scen, rate)
    end  = ENDYEAR[scen]

    ds_nc = nc.Dataset(path)
    lats = ds_nc.variables['lat'][:]
    lons = ds_nc.variables['lon'][:]
    time = xr.cftime_range("0001-01", periods=end, freq="YS")
    data = ds_nc.variables[varname][:]

    ds = xr.Dataset(
        data_vars={varname: (['time','lat','lon'], data)},
        coords={'time': time, 'lat': lats, 'lon': lons}
    )

    reg_mean = ds[varname].where(
        (ds.lat < 50) & (ds.lat > 20) & (ds.lon > 110) & (ds.lon < 150),
        drop=True
    ).mean(dim=['lat','lon'])

    s_up   = inclusive_1based_to_slice(*UP_YEARS)
    s_peak = inclusive_1based_to_slice(*PEAK_YEARS[scen])
    s_down = inclusive_1based_to_slice(*DOWN_YEARS[scen])

    up   = reg_mean.isel(time=s_up).values
    peak = reg_mean.isel(time=s_peak).values
    down = reg_mean.isel(time=s_down).values

    # exp 라벨 (그림에서는 커스텀으로 대체하지만 통계 식별용)
    exp_label = f"{scen} \u00B11% yr^{{-1}}".replace("1%", f"{rate}%")  # 시각용 문자열
    return pd.DataFrame({'Up': up, 'Peak': peak, 'Down': down}).assign(exp=exp_label)

# =========================
# 변수/축 레이블
# =========================
rows_vars  = ['rx5day','rx1day','r95','r99']
ylabels    = ['mm 5day$^{-1}$','mm day$^{-1}$','day','day']
scenarios  = ['A','B','C','D']
letters = list("abcdefghijklmnop")

# =========================
# 통계 저장 컨테이너
# =========================
records = []

# =========================
# exp 라벨 파서 & 표기 변환
# =========================
def parse_exp_label(exp_label: str):
    # 예: "A ±1% yr^{-1}" -> ('A', '1')
    m = re.match(r'^([A-D])\s±(\d)%', exp_label)
    if m:
        return m.group(1), m.group(2)
    return exp_label, ""

def exp_to_plain(exp_label: str):
    scen, rate = parse_exp_label(exp_label)
    return f"{scen}\u00B1{rate}%/yr"

# =========================
# 고정 높이 별표/브래킷 주석 함수
# =========================
def p_to_star(p):
    if p < 1e-2: return '**'
    if p < 0.05: return '*'
    return 'ns'

def annotate_fixed_height(ax, mdf, rel_offset=0.10, width=0.35, lw=1.8, fontsize=14):
    """
    rel_offset: 브래킷 높이를 '데이터 범위(data_range)의 비율'로 지정.
    """
    cur_ymin, cur_ymax = ax.get_ylim()
    vals = mdf['value'].to_numpy()
    data_min = np.nanmin(vals)
    data_max = np.nanmax(vals)
    data_range = max(1e-9, data_max - data_min)

    y_fixed = data_max + rel_offset * data_range
    new_top = max(cur_ymax, y_fixed + 0.15 * data_range)
    ax.set_ylim(cur_ymin, new_top)

    exps = list(pd.unique(mdf['exp']))
    for i, exp_label in enumerate(exps):
        g = mdf.loc[mdf['exp'] == exp_label]
        up   = g.loc[g['ramp'] == 'Up',   'value'].values
        down = g.loc[g['ramp'] == 'Down', 'value'].values

        if len(up) > 1 and len(down) > 1:
            _, p = ttest_ind(up, down, equal_var=False, nan_policy='omit')
        else:
            p = 1.0

        ax.plot([i - width, i - width, i + width, i + width],
                [y_fixed, y_fixed + 0.01 * data_range,
                 y_fixed + 0.01 * data_range, y_fixed],
                lw=lw, c='black')
        ax.text(i, y_fixed + 0.012 * data_range, p_to_star(p),
                ha='center', va='bottom', fontsize=fontsize)

# =========================
# 플로팅
# =========================
sns.set(style="white")
fig, axs = plt.subplots(4, 4, figsize=(20, 18))
axs = axs.reshape(4, 4)

for r, varname in enumerate(rows_vars):
    for c, scen in enumerate(scenarios):
        ax = axs[r, c]

        df1 = scenario_df(varname, scen, 1)
        df2 = scenario_df(varname, scen, 2)
        cdf = pd.concat([df1, df2], ignore_index=True)
        mdf = pd.melt(cdf, id_vars=['exp'], var_name='ramp', value_name='value')

        # ===== 요약통계 수집 =====
        grp = (
            mdf.groupby(['exp', 'ramp'])['value']
               .agg(min='min', max='max', mean='mean')
               .reset_index()
        )
        var_pretty = {'rx5day':'Rx5day', 'rx1day':'Rx1day', 'r95':'R95', 'r99':'R99'}[varname]
        for _, row in grp.iterrows():
            scen_label, rate_label = parse_exp_label(row['exp'])
            records.append({
                'variable': var_pretty,
                'scenario': scen_label,
                'rate_%_per_yr': rate_label,
                'phase': f"P_{row['ramp']}",
                'min': float(row['min']),
                'max': float(row['max']),
                'mean': float(row['mean']),
            })

        # ===== 박스플롯 =====
        sns.boxplot(
            x='exp', y='value', hue='ramp',
            data=mdf, linewidth=1, width=0.6, showfliers=False, ax=ax
        )

        # y축 라벨
        if c == 0:
            ax.set_ylabel(ylabels[r], fontproperties=font_label)
        else:
            ax.set_ylabel('')

        # 제목 (좌측 상단)
        letter = letters[r*4 + c]
        title_str = f"({letter}) {scen} | {var_pretty}"
        ax.set_title(title_str, fontproperties=font_title, loc='left', pad=12)

        # x축: 축제목은 비우고, 틱 라벨은 평문으로 표시
        exps = list(pd.unique(mdf['exp']))
        ax.set_xlabel('')
        ax.set_xticks(range(len(exps)))
        ax.set_xticklabels([exp_to_plain(e) for e in exps], fontproperties=font_tick)
        ax.tick_params(axis='x', which='both', length=0)  # 틱 마크 숨김

        # y축 포맷
        ax.tick_params(axis='y', labelsize=10)
        if varname in ['rx5day', 'rx1day', 'r95']:
            ax.yaxis.set_major_formatter(ticker.FormatStrFormatter('%d'))

        # ===== 고정 높이 별표/브래킷 =====
        annotate_fixed_height(ax, mdf, rel_offset=0.10, width=0.35, lw=1.6, fontsize=14)

        # 내부 레전드 제거
        leg = ax.get_legend()
        if leg:
            leg.remove()

# ===== 레전드: 전체 Figure 바깥 '우측 상단' =====
handles, labels = axs[0,0].get_legend_handles_labels()
leg = fig.legend(
    handles, ['P_Up', 'P_Peak', 'P_Down'],
    loc='upper right',
    bbox_to_anchor=(1.10, 0.965),   # Figure 오른쪽 위 밖으로 살짝
    borderaxespad=0.0,
    frameon=True,
    prop=font_leg
)
leg.get_frame().set_facecolor('none')
leg.get_frame().set_edgecolor('black')
leg.get_frame().set_linewidth(2.0)

# 스파인/틱/그리드 스타일
for ax in fig.get_axes():
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
        spine.set_edgecolor('black')
    ax.tick_params(axis='y', length=8, width=2, labelsize=16)
    ax.tick_params(axis='x', length=8, width=2, labelsize=20)
    ax.grid(False)

plt.tight_layout()

# =========================
# 통계 파일 저장
# =========================
stats_df = pd.DataFrame.from_records(records)
order_var = ['Rx5day', 'Rx1day', 'R95', 'R99']
order_scen = ['A', 'B', 'C', 'D']
order_rate = ['1', '2']
order_phase = ['P_Up', 'P_Peak', 'P_Down']
stats_df['variable'] = pd.Categorical(stats_df['variable'], order_var)
stats_df['scenario'] = pd.Categorical(stats_df['scenario'], order_scen)
stats_df['rate_%_per_yr'] = pd.Categorical(stats_df['rate_%_per_yr'], order_rate)
stats_df['phase'] = pd.Categorical(stats_df['phase'], order_phase)
stats_df = stats_df.sort_values(['variable', 'scenario', 'rate_%_per_yr', 'phase'])

out_txt = '/home/leemw/image/sci_paper/20250818/supp3/supp3.txt'
out_csv = '/home/leemw/image/sci_paper/20250818/supp3/supp3.csv'
stats_df.to_csv(out_txt, sep='\t', index=False, float_format='%.6f')
stats_df.to_csv(out_csv, index=False, float_format='%.6f')
print(f"Saved stats to:\n- {out_txt}\n- {out_csv}")

# ===== 그림 저장 =====
plt.savefig('/home/leemw/image/sci_paper/20250818/supp3/supp3.png', dpi=300, bbox_inches='tight')
plt.savefig('/home/leemw/image/sci_paper/20250818/supp3/supp3.eps', format='eps', dpi=300, bbox_inches='tight')

