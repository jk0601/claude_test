import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import base64
from io import BytesIO

# 한글 폰트 설정
matplotlib.rcParams['font.family'] = 'Malgun Gothic'
matplotlib.rcParams['axes.unicode_minus'] = False

# Excel 파일 읽기
df = pd.read_excel('sales.xlsx')

# 마지막 행(연간합계) 제거
df = df[:-1]

# 첫 번째 컬럼을 월로 설정
df.columns = ['월', '제품A', '제품B', '제품C', '기타', '합계', '성장률']

# 월별 총 매출 계산
df['월별총매출'] = df[['제품A', '제품B', '제품C', '기타']].sum(axis=1)

# 차트 1: 월별 총 매출 추이
fig1, ax1 = plt.subplots(figsize=(12, 6))
ax1.plot(df['월'], df['월별총매출'], marker='o', linewidth=2, markersize=8, color='#2E86AB')
ax1.fill_between(range(len(df)), df['월별총매출'], alpha=0.3, color='#2E86AB')
ax1.set_xlabel('월', fontsize=12, fontweight='bold')
ax1.set_ylabel('매출 (원)', fontsize=12, fontweight='bold')
ax1.set_title('월별 총 매출 추이', fontsize=16, fontweight='bold', pad=20)
ax1.grid(True, alpha=0.3, linestyle='--')
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
plt.xticks(rotation=45)
plt.tight_layout()

# 이미지를 base64로 인코딩
buffer1 = BytesIO()
plt.savefig(buffer1, format='png', dpi=100, bbox_inches='tight')
buffer1.seek(0)
image1_base64 = base64.b64encode(buffer1.read()).decode()
plt.close()

# 차트 2: 제품별 매출 추이 (스택 영역 차트)
fig2, ax2 = plt.subplots(figsize=(12, 6))
products = ['제품A', '제품B', '제품C', '기타']
colors = ['#A23B72', '#F18F01', '#C73E1D', '#6A994E']

ax2.stackplot(range(len(df)),
              df['제품A'], df['제품B'], df['제품C'], df['기타'],
              labels=products, colors=colors, alpha=0.8)
ax2.set_xlabel('월', fontsize=12, fontweight='bold')
ax2.set_ylabel('매출 (원)', fontsize=12, fontweight='bold')
ax2.set_title('제품별 월별 매출 추이 (누적)', fontsize=16, fontweight='bold', pad=20)
ax2.legend(loc='upper left', framealpha=0.9)
ax2.grid(True, alpha=0.3, linestyle='--')
ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
ax2.set_xticks(range(len(df)))
ax2.set_xticklabels(df['월'], rotation=45)
plt.tight_layout()

buffer2 = BytesIO()
plt.savefig(buffer2, format='png', dpi=100, bbox_inches='tight')
buffer2.seek(0)
image2_base64 = base64.b64encode(buffer2.read()).decode()
plt.close()

# 차트 3: 제품별 매출 비중 (파이 차트)
fig3, ax3 = plt.subplots(figsize=(10, 8))
total_by_product = df[products].sum()
ax3.pie(total_by_product, labels=products, autopct='%1.1f%%', startangle=90, colors=colors)
ax3.set_title('연간 제품별 매출 비중', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()

buffer3 = BytesIO()
plt.savefig(buffer3, format='png', dpi=100, bbox_inches='tight')
buffer3.seek(0)
image3_base64 = base64.b64encode(buffer3.read()).decode()
plt.close()

# 차트 4: 제품별 월별 매출 (그룹 바 차트)
fig4, ax4 = plt.subplots(figsize=(14, 6))
x = range(len(df))
width = 0.2
for i, product in enumerate(products):
    ax4.bar([xi + width*i for xi in x], df[product], width, label=product, color=colors[i])
ax4.set_xlabel('월', fontsize=12, fontweight='bold')
ax4.set_ylabel('매출 (원)', fontsize=12, fontweight='bold')
ax4.set_title('제품별 월별 매출 비교', fontsize=16, fontweight='bold', pad=20)
ax4.set_xticks([xi + width*1.5 for xi in x])
ax4.set_xticklabels(df['월'], rotation=45)
ax4.legend(loc='upper left')
ax4.grid(True, alpha=0.3, linestyle='--', axis='y')
ax4.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
plt.tight_layout()

buffer4 = BytesIO()
plt.savefig(buffer4, format='png', dpi=100, bbox_inches='tight')
buffer4.seek(0)
image4_base64 = base64.b64encode(buffer4.read()).decode()
plt.close()

# 통계 계산
total_sales = df['월별총매출'].sum()
avg_monthly_sales = df['월별총매출'].mean()
max_month = df.loc[df['월별총매출'].idxmax(), '월']
max_sales = df['월별총매출'].max()
min_month = df.loc[df['월별총매출'].idxmin(), '월']
min_sales = df['월별총매출'].min()

# HTML 리포트 생성
html_content = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>월별 매출 분석 리포트</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            color: #333;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }}
        .header p {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }}
        .stat-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 12px rgba(0,0,0,0.15);
        }}
        .stat-card h3 {{
            color: #667eea;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }}
        .stat-card .value {{
            font-size: 1.8em;
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }}
        .stat-card .label {{
            color: #666;
            font-size: 0.9em;
        }}
        .content {{
            padding: 40px;
        }}
        .chart-section {{
            margin-bottom: 50px;
        }}
        .chart-section h2 {{
            color: #667eea;
            font-size: 1.8em;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }}
        .chart-container {{
            background: white;
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}
        .chart-container img {{
            width: 100%;
            height: auto;
            border-radius: 10px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            background: white;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        th {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            text-align: right;
            font-weight: 600;
        }}
        th:first-child {{
            text-align: left;
        }}
        td {{
            padding: 12px 15px;
            text-align: right;
            border-bottom: 1px solid #eee;
        }}
        td:first-child {{
            text-align: left;
            font-weight: 600;
            color: #667eea;
        }}
        tr:hover {{
            background: #f8f9fa;
        }}
        .footer {{
            background: #f8f9fa;
            padding: 30px;
            text-align: center;
            color: #666;
            border-top: 1px solid #eee;
        }}
        .highlight {{
            color: #667eea;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 월별 매출 분석 리포트</h1>
            <p>연간 매출 데이터 분석 및 시각화</p>
        </div>

        <div class="stats">
            <div class="stat-card">
                <h3>연간 총 매출</h3>
                <div class="value">₩{total_sales:,.0f}</div>
                <div class="label">전체 매출액</div>
            </div>
            <div class="stat-card">
                <h3>월 평균 매출</h3>
                <div class="value">₩{avg_monthly_sales:,.0f}</div>
                <div class="label">12개월 평균</div>
            </div>
            <div class="stat-card">
                <h3>최고 매출 월</h3>
                <div class="value">{max_month}</div>
                <div class="label">₩{max_sales:,.0f}</div>
            </div>
            <div class="stat-card">
                <h3>최저 매출 월</h3>
                <div class="value">{min_month}</div>
                <div class="label">₩{min_sales:,.0f}</div>
            </div>
        </div>

        <div class="content">
            <div class="chart-section">
                <h2>📈 월별 총 매출 추이</h2>
                <div class="chart-container">
                    <img src="data:image/png;base64,{image1_base64}" alt="월별 총 매출 추이">
                </div>
            </div>

            <div class="chart-section">
                <h2>📊 제품별 월별 매출 추이 (누적)</h2>
                <div class="chart-container">
                    <img src="data:image/png;base64,{image2_base64}" alt="제품별 월별 매출 추이">
                </div>
            </div>

            <div class="chart-section">
                <h2>🥧 연간 제품별 매출 비중</h2>
                <div class="chart-container">
                    <img src="data:image/png;base64,{image3_base64}" alt="제품별 매출 비중">
                </div>
            </div>

            <div class="chart-section">
                <h2>📊 제품별 월별 매출 비교</h2>
                <div class="chart-container">
                    <img src="data:image/png;base64,{image4_base64}" alt="제품별 월별 매출 비교">
                </div>
            </div>

            <div class="chart-section">
                <h2>📋 월별 상세 매출 데이터</h2>
                <table>
                    <thead>
                        <tr>
                            <th>월</th>
                            <th>제품A</th>
                            <th>제품B</th>
                            <th>제품C</th>
                            <th>기타</th>
                            <th>월별 총 매출</th>
                        </tr>
                    </thead>
                    <tbody>
"""

# 테이블 데이터 추가
for _, row in df.iterrows():
    html_content += f"""
                        <tr>
                            <td>{row['월']}</td>
                            <td>₩{row['제품A']:,.0f}</td>
                            <td>₩{row['제품B']:,.0f}</td>
                            <td>₩{row['제품C']:,.0f}</td>
                            <td>₩{row['기타']:,.0f}</td>
                            <td>₩{row['월별총매출']:,.0f}</td>
                        </tr>
"""

# 총계 행 추가
html_content += f"""
                        <tr style="background: #f8f9fa; font-weight: bold; font-size: 1.1em;">
                            <td>총계</td>
                            <td>₩{df['제품A'].sum():,.0f}</td>
                            <td>₩{df['제품B'].sum():,.0f}</td>
                            <td>₩{df['제품C'].sum():,.0f}</td>
                            <td>₩{df['기타'].sum():,.0f}</td>
                            <td style="color: #667eea;">₩{total_sales:,.0f}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div class="footer">
            <p>Generated by Sales Analysis Report Generator</p>
            <p style="margin-top: 10px; font-size: 0.9em;">© 2026 All rights reserved</p>
        </div>
    </div>
</body>
</html>
"""

# HTML 파일 저장
with open('sales_report.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("HTML 리포트가 성공적으로 생성되었습니다: sales_report.html")
print(f"\n주요 통계:")
print(f"  - 연간 총 매출: {total_sales:,.0f}원")
print(f"  - 월 평균 매출: {avg_monthly_sales:,.0f}원")
print(f"  - 최고 매출: {max_month} ({max_sales:,.0f}원)")
print(f"  - 최저 매출: {min_month} ({min_sales:,.0f}원)")
