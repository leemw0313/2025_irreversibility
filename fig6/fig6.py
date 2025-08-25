import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties
# jja data
jun_d = [0.170312, 0.356517, -0.181872, 0.0565604, -0.0608934]
jul_d = [0.379293, 0.182468, 0.0682324, 0.0116057, 0.116987]
aug_d = [0.484863, 0.0574664, 0.173466, -0.00910313, 0.263034]
var = [r'$\Delta$P-E', r'$\Delta$ThDy', r'$\Delta$Dy', r'$\Delta$Eddy', 'Res']
df2 = pd.DataFrame({'jun_d': jun_d, 'jul_d': jul_d, 'aug_d': aug_d}, index=var)

# scenario data
jja_a = [0.128718, 0.0232531, 0.0362673, 0.00555116, 0.0636464]
jja_b = [0.158514, 0.0695718, 0.0424689, -0.00614021, 0.0526135]
jja_c = [0.201476, 0.0781462, 0.0370126, -0.00452509, 0.0908423]
jja_d = [0.344823, 0.185237, 0.0303886, 0.00796939, 0.121228]

df1 = pd.DataFrame({'jja_a': jja_a, 'jja_b': jja_b, 'jja_c': jja_c, 'jja_d': jja_d}, index=var)
# Font 설정
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'
font_prop1 = FontProperties(fname=font_path, size=14)
font_prop2 = FontProperties(fname=font_path, size=24)
font_prop3 = FontProperties(fname=font_path, size=16)

# 그림 사이즈, 바 굵기 조정
fig, axs = plt.subplots(1, 2, figsize=(12, 5))
fig.tight_layout(pad=4.0)
bar_width1 = 0.15
bar_width2 = 0.20
index = np.arange(5)

# 첫 번째 subplot
b1 = axs[0].bar(index, df1['jja_a'], bar_width1, align='edge', edgecolor='black', linewidth=1, alpha=1.0, color='#0072B2', label='A \u00B11%/yr')
b2 = axs[0].bar(index + bar_width1, df1['jja_b'], bar_width1, align='edge', edgecolor='black', linewidth=0.5, alpha=1.0, color='#009E73', label='B \u00B11%/yr')
b3 = axs[0].bar(index + 2 * bar_width1, df1['jja_c'], bar_width1, align='edge', edgecolor='black', linewidth=1, alpha=1.0, color='#E69F00', label='C \u00B11%/yr')
b4 = axs[0].bar(index + 3 * bar_width1, df1['jja_d'], bar_width1, align='edge', edgecolor='black', linewidth=1, alpha=1.0, color='#D55E00', label='D \u00B11%/yr')
axs[0].set_title('(a) Moisture Budget | Scenario', fontproperties=font_prop2, loc='left', pad=10)
#axs[0].legend(loc='lower center', ncols=4, bbox_to_anchor=(0.5, -0.17), edgecolor='black', borderaxespad=0, prop=font_prop1)
leg = axs[0].legend(
    loc='lower center',
    ncols=4,
    bbox_to_anchor=(0.5, -0.25),
    edgecolor='black',
    borderaxespad=0,
    prop=font_prop1,
    fontsize=14,
    columnspacing=0.6,    # 항목 간 가로 간격
    handletextpad=0.3     # 마커와 텍스트 사이 간격
)
leg.get_frame().set_facecolor('none')   # 내부 색 투명
leg.get_frame().set_edgecolor('black')  # 테두리 색
leg.get_frame().set_linewidth(2.0)      # 테두리 굵기

axs[0].set_xticks(index + 2 * bar_width1)
axs[0].set_xticklabels(var, fontproperties=font_prop1)
#axs[0].set_yticklabels(axs[0].get_yticklabels(), fontproperties=font_prop1)
#axs[0].set_yticklabels(['{:,.1f}'.format(x) if x >= 0 else u'\u2212{:,.1f}'.format(-x) for x in axs[0].get_yticks()], fontproperties=font_prop1)

# 두 번째 subplot
b1 = axs[1].bar(index, df2['jun_d'], bar_width2, align='edge', edgecolor='black', linewidth=1, alpha=1, color='#F0E442', label='June')
b2 = axs[1].bar(index + bar_width2, df2['jul_d'], bar_width2, align='edge', edgecolor='black', linewidth=1, alpha=1, color='#CC79A7', label='July')
b3 = axs[1].bar(index + 2 * bar_width2, df2['aug_d'], bar_width2, align='edge', edgecolor='black', linewidth=1, alpha=1, color='#56B4E9', label='August')
axs[1].set_title('(b) Moisture Budget | Month', fontproperties=font_prop2, loc='left', pad=10)
#axs[1].legend(loc='lower center', ncols=3, bbox_to_anchor=(0.5, -0.17), edgecolor='black', borderaxespad=0, prop=font_prop1)
leg = axs[1].legend(
    loc='lower center', ncols=3, bbox_to_anchor=(0.5, -0.25),
    edgecolor='black', borderaxespad=0, prop=font_prop1, fontsize=14
)
leg.get_frame().set_facecolor('none')   # 내부 색 투명
leg.get_frame().set_edgecolor('black')  # 테두리 색
leg.get_frame().set_linewidth(2.0)      # 테두리 굵기
axs[1].set_xticks(index + 1.5 * bar_width2)
axs[1].set_xticklabels(var, fontproperties=font_prop1)
#axs[1].set_yticklabels(axs[1].get_yticklabels(), fontproperties=font_prop1)
#axs[1].set_yticklabels(['{:,.1f}'.format(x) if x >= 0 else u'\u2212{:,.1f}'.format(-x) for x in axs[1].get_yticks()], fontproperties=font_prop1)

# 공통 설정
for ax in axs:
    ax.axvline(x=0.8, color='black', linestyle='--')
    ax.axhline(0, 0, 1, color='black', linestyle='solid', linewidth=1)
#    ax.set_ylabel('mm day$^{-1}$', size=14, fontproperties=font_prop1)
axs[0].set_ylabel('mm day$^{-1}$', size=16, fontproperties=font_prop3, labelpad=5)
axs[1].set_ylabel('mm day$^{-1}$', size=16, fontproperties=font_prop3, labelpad=-5)

for ax in fig.get_axes():
    # 스파인(바깥 박스) 선 굵기/색상
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
        spine.set_edgecolor('black')

    # tick 길이/두께/라벨 크기
    ax.tick_params(axis='both', length=8, width=2, labelsize=16)

    # grid 제거
    ax.grid(False)

plt.subplots_adjust(left=0.05, bottom=0.1, right=0.95, top=0.9, wspace=0.25, hspace=0.3)
plt.savefig('/home/leemw/image/sci_paper/20250818/fig6/fig6.png', bbox_inches='tight', dpi=300)
plt.savefig('/home/leemw/image/sci_paper/20250818/fig6/fig6.svg', bbox_inches='tight', dpi=300)
