import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.font_manager import FontProperties
import matplotlib as mpl

# =========================
# 1) 폰트 설정
# =========================
font_path = '/home/leemw/code/font/TimesNewRoman/timesnewroman.ttf'  # 필요시 경로 수정
font_title = FontProperties(fname=font_path, size=32)  # 제목
font_label = FontProperties(fname=font_path, size=22)  # 축 라벨
font_tick  = FontProperties(fname=font_path, size=16)  # 눈금
font_leg   = FontProperties(fname=font_path, size=18)  # 범례
font_box   = FontProperties(fname=font_path, size=24)  # 박스 내부/위 텍스트

# SVG에서 글자를 윤곽선으로 변환하지 않도록 (벡터 텍스트 유지)
mpl.rcParams['svg.fonttype'] = 'none'

# =========================
# 2) 데이터 로드/정리
# =========================
file_path = '/home/leemw/code/co2/탄소농도.xlsx'
data = pd.read_excel(file_path, sheet_name='Sheet1', skiprows=3)

data.columns = [
    "Year", "Time", "D_Experiment", "D_Null", 
    "C_Experiment", "C_Null", "B_Experiment", 
    "B_Null", "A_Experiment", "A_Null"
]

data = data.dropna(subset=["Year"])
# 연도 보정(1부터 시작하는 해석적 축)
data["Year"] = data["Year"].astype(int) - 1849

# =========================
# 3) 스타일 & 색상
# =========================
colors = {"D": "red", "C": "orange", "B": "green", "A": "blue"}

# =========================
# 4) 플롯
# =========================
fig, ax = plt.subplots(figsize=(12, 7))

# 실험(±1%/yr)과 Null(±2%/yr) 곡선
ax.plot(data["Year"], data["A_Experiment"], color=colors["A"], label="A \u00B11%/yr")
ax.plot(data["Year"], data["A_Null"],       color=colors["A"], linestyle='dotted', label="A \u00B12%/yr")
ax.plot(data["Year"], data["B_Experiment"], color=colors["B"], label="B \u00B11%/yr")
ax.plot(data["Year"], data["B_Null"],       color=colors["B"], linestyle='dotted', label="B \u00B12%/yr")
ax.plot(data["Year"], data["C_Experiment"], color=colors["C"], label="C \u00B11%/yr")
ax.plot(data["Year"], data["C_Null"],       color=colors["C"], linestyle='dotted', label="C \u00B12%/yr")
ax.plot(data["Year"], data["D_Experiment"], color=colors["D"], label="D \u00B11%/yr")
ax.plot(data["Year"], data["D_Null"],       color=colors["D"], linestyle='dotted', label="D \u00B12%/yr")

# 강조 박스 (Up / Peak / Down)
highlight_ranges = [(1, 30, "P_Up"), (126, 155, "P_Peak"), (251, 280, "P_Down")]
ymin = data["D_Experiment"].min()
ymax = data["D_Experiment"].max()

for start, end, title in highlight_ranges:
    ax.add_patch(
        patches.Rectangle(
            (start, ymin),
            end - start,
            ymax - ymin,
            color='lightblue',
            alpha=0.5,
            linewidth=0
        )
    )
    # 박스 제목
    ax.text(
        (start + end) / 2,
        ymax - 50,
        title,
        color="black",
        ha="center",
        va="center",
        fontproperties=font_box
    )

# =========================
# 5) 라벨/제목/범례/테두리/눈금
# =========================
# 제목(필요하면 주석 해제)
# ax.set_title(r'CO$_2$ concentration', loc='left', pad=20, fontproperties=font_title)

# 축 라벨
#ax.set_xlabel('Year', fontproperties=font_label, labelpad=6)
ax.set_ylabel('ppm', fontproperties=font_label, labelpad=6)

# 범례
leg = ax.legend(prop=font_leg)
leg.get_frame().set_facecolor('none')
leg.get_frame().set_edgecolor('black')

# 테두리(스파인)
for spine in ax.spines.values():
    spine.set_linewidth(2.0)
    spine.set_edgecolor('black')

# 눈금 스타일(길이/두께) + 눈금 폰트 적용
ax.tick_params(axis='both', length=8, width=2)
for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontproperties(font_tick)

# 격자 제거
ax.grid(False)

# 레이아웃 및 저장
plt.tight_layout()
plt.savefig('/home/leemw/image/sci_paper/20250818/fig1/fig1.png', dpi=600, bbox_inches='tight', facecolor='white')
plt.savefig('/home/leemw/image/sci_paper/20250818/fig1/fig1.svg', dpi=600, bbox_inches='tight')
