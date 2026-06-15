import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import io
import base64
from datetime import datetime
import os

# 페이지 설정
st.set_page_config(
    page_title="매출 분석 리포트 생성기",
    page_icon="📊",
    layout="wide"
)

# 한글 폰트 설정
matplotlib.rcParams['font.family'] = 'Malgun Gothic'
matplotlib.rcParams['axes.unicode_minus'] = False

def analyze_monthly_sales(df):
    """월별매출 시트 분석"""
    if df.iloc[-1, 0] in ['연간합계', '총계', '합계']:
        df = df[:-1]

    first_col = df.columns[0]
    df = df.rename(columns={first_col: '월'})
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    df['월별총매출'] = df[numeric_cols].sum(axis=1)

    return df, numeric_cols

def analyze_channel_sales(df):
    """채널별매출 시트 분석"""
    if df.iloc[-1, 0] in ['합계', '총계']:
        df = df[:-1]

    first_col = df.columns[0]
    df = df.rename(columns={first_col: '채널'})
    numeric_cols = [col for col in df.columns if 'Q' in str(col) or '월' in str(col)]

    return df, numeric_cols

def analyze_product_detail(df):
    """상품상세 시트 분석"""
    month_cols = [col for col in df.columns if '월' in str(col) and col != '연간판매량']

    # 각 상품의 월별 판매액 계산
    for month in month_cols:
        if month in df.columns and '단가(원)' in df.columns:
            df[f'{month}_매출'] = df[month] * df['단가(원)']

    return df, month_cols

def create_monthly_chart_1(df):
    """월별 총 매출 추이"""
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df['월'], df['월별총매출'], marker='o', linewidth=2, markersize=8, color='#2E86AB')
    ax.fill_between(range(len(df)), df['월별총매출'], alpha=0.3, color='#2E86AB')
    ax.set_xlabel('월', fontsize=12, fontweight='bold')
    ax.set_ylabel('매출 (원)', fontsize=12, fontweight='bold')
    ax.set_title('월별 총 매출 추이', fontsize=16, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    plt.xticks(rotation=45)
    plt.tight_layout()
    return fig

def create_monthly_chart_2(df, products):
    """제품별 매출 추이 (스택)"""
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ['#A23B72', '#F18F01', '#C73E1D', '#6A994E', '#3D5A80', '#EE6C4D']
    product_data = [df[product].values for product in products[:6]]

    ax.stackplot(range(len(df)), *product_data,
                 labels=products[:6], colors=colors[:len(products)], alpha=0.8)
    ax.set_xlabel('월', fontsize=12, fontweight='bold')
    ax.set_ylabel('매출 (원)', fontsize=12, fontweight='bold')
    ax.set_title('제품별 월별 매출 추이 (누적)', fontsize=16, fontweight='bold', pad=20)
    ax.legend(loc='upper left', framealpha=0.9)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels(df['월'], rotation=45)
    plt.tight_layout()
    return fig

def create_channel_chart_1(df, quarters):
    """채널별 분기 매출"""
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

    x = range(len(df))
    width = 0.8 / len(quarters)

    for i, quarter in enumerate(quarters):
        ax.bar([xi + width*i for xi in x], df[quarter], width,
               label=quarter, color=colors[i % len(colors)])

    ax.set_xlabel('판매채널', fontsize=12, fontweight='bold')
    ax.set_ylabel('매출 (원)', fontsize=12, fontweight='bold')
    ax.set_title('채널별 분기별 매출', fontsize=16, fontweight='bold', pad=20)
    ax.set_xticks([xi + width*(len(quarters)-1)/2 for xi in x])
    ax.set_xticklabels(df['채널'], rotation=45, ha='right')
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3, linestyle='--', axis='y')
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    plt.tight_layout()
    return fig

def create_channel_chart_2(df):
    """채널별 총 매출 비중"""
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

    # 숫자 컬럼만 선택해서 합계 계산
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
    total_by_channel = df[numeric_cols].sum(axis=1)

    ax.pie(total_by_channel, labels=df['채널'], autopct='%1.1f%%',
           startangle=90, colors=colors)
    ax.set_title('채널별 총 매출 비중', fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    return fig

def create_product_chart_1(df, month_cols):
    """상품별 월 판매량 추이 (상위 5개)"""
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6']

    # 총 판매량 기준 상위 5개 상품
    df['총판매량'] = df[month_cols].sum(axis=1)
    top5 = df.nlargest(5, '총판매량')

    for i, (idx, row) in enumerate(top5.iterrows()):
        values = [row[col] for col in month_cols]
        ax.plot(month_cols, values, marker='o', label=row['상품명'][:20],
                color=colors[i], linewidth=2)

    ax.set_xlabel('월', fontsize=12, fontweight='bold')
    ax.set_ylabel('판매량', fontsize=12, fontweight='bold')
    ax.set_title('상위 5개 상품 월별 판매량 추이', fontsize=16, fontweight='bold', pad=20)
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3, linestyle='--')
    plt.xticks(rotation=45)
    plt.tight_layout()
    return fig

def create_product_chart_2(df):
    """카테고리별 판매 비중"""
    fig, ax = plt.subplots(figsize=(10, 8))

    if '카테고리' in df.columns:
        category_sales = df.groupby('카테고리')['총판매량'].sum()
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']

        ax.pie(category_sales, labels=category_sales.index, autopct='%1.1f%%',
               startangle=90, colors=colors)
        ax.set_title('카테고리별 판매 비중', fontsize=16, fontweight='bold', pad=20)

    plt.tight_layout()
    return fig

def fig_to_base64(fig):
    """Figure를 base64로 변환"""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return img_base64

# 메인 앱
st.title("📊 매출 분석 리포트 생성기 (다중 시트 지원)")
st.markdown("---")

st.markdown("""
### 사용 방법
1. Excel 파일(.xlsx)을 업로드하세요
2. 모든 시트가 자동으로 분석됩니다
   - **월별매출**: 월별/제품별 매출 분석
   - **채널별매출**: 판매채널별 분기 매출 분석
   - **상품상세**: 상품별 월별 판매량 분석
3. HTML/PDF 리포트를 다운로드할 수 있습니다
""")

st.markdown("---")

# 파일 업로드
uploaded_file = st.file_uploader("Excel 파일 업로드", type=['xlsx', 'xls'])

if uploaded_file is not None:
    try:
        # 모든 시트 읽기
        excel_file = pd.ExcelFile(uploaded_file)
        sheet_names = excel_file.sheet_names

        st.success(f"✅ 파일이 업로드되었습니다! ({len(sheet_names)}개 시트 발견)")
        st.info(f"📑 시트 목록: {', '.join(sheet_names)}")

        # 탭 생성
        tabs = st.tabs(["📊 통합 대시보드"] + [f"📄 {name}" for name in sheet_names])

        # 각 시트 데이터 읽기
        sheets_data = {}
        for sheet_name in sheet_names:
            sheets_data[sheet_name] = pd.read_excel(excel_file, sheet_name=sheet_name)

        # 통합 대시보드
        with tabs[0]:
            st.markdown("## 📊 전체 요약")

            # 월별매출 분석
            if '월별매출' in sheets_data:
                df_monthly, products = analyze_monthly_sales(sheets_data['월별매출'].copy())

                col1, col2, col3, col4 = st.columns(4)
                total_sales = df_monthly['월별총매출'].sum()
                avg_monthly = df_monthly['월별총매출'].mean()
                max_month = df_monthly.loc[df_monthly['월별총매출'].idxmax(), '월']
                max_sales = df_monthly['월별총매출'].max()

                col1.metric("연간 총 매출", f"₩{total_sales:,.0f}")
                col2.metric("월 평균 매출", f"₩{avg_monthly:,.0f}")
                col3.metric("최고 매출 월", max_month, f"₩{max_sales:,.0f}")
                col4.metric("데이터 기간", f"{len(df_monthly)}개월")

                st.markdown("---")

                # 주요 차트
                col1, col2 = st.columns(2)
                with col1:
                    st.pyplot(create_monthly_chart_1(df_monthly))
                with col2:
                    st.pyplot(create_monthly_chart_2(df_monthly, products))

        # 각 시트별 상세 탭
        for i, sheet_name in enumerate(sheet_names):
            with tabs[i + 1]:
                st.markdown(f"## {sheet_name}")
                df = sheets_data[sheet_name]

                # 데이터 미리보기
                with st.expander("📋 데이터 미리보기", expanded=False):
                    st.dataframe(df, use_container_width=True)

                # 시트별 분석
                if '월별매출' in sheet_name:
                    df_analyzed, products = analyze_monthly_sales(df.copy())

                    st.markdown("### 📈 월별 매출 분석")
                    st.pyplot(create_monthly_chart_1(df_analyzed))
                    st.pyplot(create_monthly_chart_2(df_analyzed, products))

                elif '채널별매출' in sheet_name or '채널' in sheet_name:
                    df_analyzed, quarters = analyze_channel_sales(df.copy())

                    st.markdown("### 📈 채널별 매출 분석")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.pyplot(create_channel_chart_1(df_analyzed, quarters))
                    with col2:
                        st.pyplot(create_channel_chart_2(df_analyzed))

                elif '상품' in sheet_name:
                    df_analyzed, month_cols = analyze_product_detail(df.copy())

                    st.markdown("### 📈 상품별 판매 분석")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.pyplot(create_product_chart_1(df_analyzed, month_cols))
                    with col2:
                        if '카테고리' in df_analyzed.columns:
                            st.pyplot(create_product_chart_2(df_analyzed))

        st.markdown("---")

        # 리포트 다운로드
        st.markdown("### 💾 리포트 다운로드")

        # HTML 리포트 생성
        with st.spinner('리포트를 생성하는 중...'):
            # 모든 차트를 base64로 변환
            charts_base64 = {}

            if '월별매출' in sheets_data:
                df_monthly, products = analyze_monthly_sales(sheets_data['월별매출'].copy())
                charts_base64['monthly_1'] = fig_to_base64(create_monthly_chart_1(df_monthly))
                charts_base64['monthly_2'] = fig_to_base64(create_monthly_chart_2(df_monthly, products))

            if any('채널' in name for name in sheet_names):
                channel_sheet = next((name for name in sheet_names if '채널' in name), None)
                if channel_sheet:
                    df_channel, quarters = analyze_channel_sales(sheets_data[channel_sheet].copy())
                    charts_base64['channel_1'] = fig_to_base64(create_channel_chart_1(df_channel, quarters))
                    charts_base64['channel_2'] = fig_to_base64(create_channel_chart_2(df_channel))

            if any('상품' in name for name in sheet_names):
                product_sheet = next((name for name in sheet_names if '상품' in name), None)
                if product_sheet:
                    df_product, month_cols = analyze_product_detail(sheets_data[product_sheet].copy())
                    charts_base64['product_1'] = fig_to_base64(create_product_chart_1(df_product, month_cols))
                    if '카테고리' in df_product.columns:
                        charts_base64['product_2'] = fig_to_base64(create_product_chart_2(df_product))

            # HTML 생성
            html_content = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>매출 분석 종합 리포트</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif, 'Malgun Gothic';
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
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .header p {{ font-size: 1.2em; opacity: 0.9; }}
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
        }}
        .stat-card h3 {{ color: #667eea; font-size: 0.9em; margin-bottom: 10px; }}
        .stat-card .value {{ font-size: 1.8em; font-weight: bold; color: #333; }}
        .stat-card .label {{ color: #666; font-size: 0.9em; margin-top: 5px; }}
        .content {{ padding: 40px; }}
        .section {{
            margin-bottom: 50px;
            page-break-inside: avoid;
        }}
        .section h2 {{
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
        .chart-container img {{ width: 100%; height: auto; border-radius: 10px; }}
        .footer {{
            background: #f8f9fa;
            padding: 30px;
            text-align: center;
            color: #666;
            border-top: 1px solid #eee;
        }}
        .grid-2 {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 매출 분석 종합 리포트</h1>
            <p>생성일: {datetime.now().strftime('%Y년 %m월 %d일')}</p>
            <p>시트 수: {len(sheet_names)}개 ({', '.join(sheet_names)})</p>
        </div>
"""

            # 통계 카드
            if '월별매출' in sheets_data:
                df_monthly, _ = analyze_monthly_sales(sheets_data['월별매출'].copy())
                total_sales = df_monthly['월별총매출'].sum()
                avg_monthly = df_monthly['월별총매출'].mean()
                max_month = df_monthly.loc[df_monthly['월별총매출'].idxmax(), '월']
                max_sales = df_monthly['월별총매출'].max()

                html_content += f"""
        <div class="stats">
            <div class="stat-card">
                <h3>연간 총 매출</h3>
                <div class="value">₩{total_sales:,.0f}</div>
                <div class="label">전체 매출액</div>
            </div>
            <div class="stat-card">
                <h3>월 평균 매출</h3>
                <div class="value">₩{avg_monthly:,.0f}</div>
                <div class="label">{len(df_monthly)}개월 평균</div>
            </div>
            <div class="stat-card">
                <h3>최고 매출 월</h3>
                <div class="value">{max_month}</div>
                <div class="label">₩{max_sales:,.0f}</div>
            </div>
            <div class="stat-card">
                <h3>데이터 기간</h3>
                <div class="value">{len(df_monthly)}개월</div>
                <div class="label">분석 완료</div>
            </div>
        </div>
"""

            html_content += '<div class="content">'

            # 월별매출 섹션
            if 'monthly_1' in charts_base64:
                html_content += f"""
        <div class="section">
            <h2>1. 월별 매출 분석</h2>
            <div class="chart-container">
                <img src="data:image/png;base64,{charts_base64['monthly_1']}" alt="월별 총 매출 추이">
            </div>
"""
                if 'monthly_2' in charts_base64:
                    html_content += f"""
            <div class="chart-container">
                <img src="data:image/png;base64,{charts_base64['monthly_2']}" alt="제품별 매출 추이">
            </div>
"""
                html_content += '</div>'

            # 채널별매출 섹션
            if 'channel_1' in charts_base64:
                html_content += f"""
        <div class="section">
            <h2>2. 채널별 매출 분석</h2>
            <div class="grid-2">
                <div class="chart-container">
                    <img src="data:image/png;base64,{charts_base64['channel_1']}" alt="채널별 분기 매출">
                </div>
"""
                if 'channel_2' in charts_base64:
                    html_content += f"""
                <div class="chart-container">
                    <img src="data:image/png;base64,{charts_base64['channel_2']}" alt="채널별 매출 비중">
                </div>
"""
                html_content += '</div></div>'

            # 상품상세 섹션
            if 'product_1' in charts_base64:
                html_content += f"""
        <div class="section">
            <h2>3. 상품별 판매 분석</h2>
            <div class="chart-container">
                <img src="data:image/png;base64,{charts_base64['product_1']}" alt="상품별 판매량 추이">
            </div>
"""
                if 'product_2' in charts_base64:
                    html_content += f"""
            <div class="chart-container">
                <img src="data:image/png;base64,{charts_base64['product_2']}" alt="카테고리별 비중">
            </div>
"""
                html_content += '</div>'

            html_content += """
        </div>
        <div class="footer">
            <p>Generated by Sales Analysis Report Generator</p>
            <p style="margin-top: 10px; font-size: 0.9em;">© 2026 All rights reserved</p>
        </div>
    </div>
</body>
</html>
"""

        col1, col2 = st.columns(2)

        # HTML 다운로드
        with col1:
            st.download_button(
                label="📄 HTML 리포트 다운로드",
                data=html_content,
                file_name=f"sales_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html",
                use_container_width=True
            )

        # PDF 다운로드
        with col2:
            try:
                from reportlab.lib.pagesizes import A4
                from reportlab.pdfgen import canvas
                from reportlab.lib.utils import ImageReader
                from reportlab.pdfbase import pdfmetrics
                from reportlab.pdfbase.ttfonts import TTFont

                with st.spinner('PDF를 생성하는 중...'):
                    pdf_buffer = io.BytesIO()
                    c = canvas.Canvas(pdf_buffer, pagesize=A4)
                    width, height = A4

                    # 한글 폰트 등록
                    try:
                        font_path = "C:\\Windows\\Fonts\\malgun.ttf"
                        if os.path.exists(font_path):
                            pdfmetrics.registerFont(TTFont('Malgun', font_path))
                            c.setFont('Malgun', 24)
                        else:
                            c.setFont('Helvetica-Bold', 24)
                    except:
                        c.setFont('Helvetica-Bold', 24)

                    # 표지
                    c.drawString(50, height - 100, "매출 분석 종합 리포트")

                    try:
                        c.setFont('Malgun', 14)
                    except:
                        c.setFont('Helvetica', 14)

                    c.drawString(50, height - 140, f"생성일: {datetime.now().strftime('%Y년 %m월 %d일')}")
                    c.drawString(50, height - 165, f"시트 수: {len(sheet_names)}개")

                    # 월별매출 분석
                    if '월별매출' in sheets_data:
                        df_monthly, products = analyze_monthly_sales(sheets_data['월별매출'].copy())

                        c.showPage()
                        try:
                            c.setFont('Malgun', 18)
                        except:
                            c.setFont('Helvetica-Bold', 18)
                        c.drawString(50, height - 50, "1. 월별 매출 분석")

                        try:
                            c.setFont('Malgun', 12)
                        except:
                            c.setFont('Helvetica', 12)

                        y_pos = height - 90
                        total = df_monthly['월별총매출'].sum()
                        avg = df_monthly['월별총매출'].mean()
                        c.drawString(50, y_pos, f"연간 총 매출: {total:,.0f}원")
                        y_pos -= 25
                        c.drawString(50, y_pos, f"월 평균: {avg:,.0f}원")

                        # 월별 차트
                        y_pos -= 60
                        fig = create_monthly_chart_1(df_monthly)
                        img_buf = io.BytesIO()
                        fig.savefig(img_buf, format='png', dpi=150, bbox_inches='tight')
                        img_buf.seek(0)
                        c.drawImage(ImageReader(img_buf), 50, y_pos - 280, width=500, height=260)
                        plt.close(fig)

                    # 채널별매출 분석
                    if '채널별매출' in sheets_data or any('채널' in name for name in sheet_names):
                        channel_sheet = next((name for name in sheet_names if '채널' in name), None)
                        if channel_sheet:
                            df_channel, quarters = analyze_channel_sales(sheets_data[channel_sheet].copy())

                            c.showPage()
                            try:
                                c.setFont('Malgun', 18)
                            except:
                                c.setFont('Helvetica-Bold', 18)
                            c.drawString(50, height - 50, "2. 채널별 매출 분석")

                            y_pos = height - 100
                            fig = create_channel_chart_1(df_channel, quarters)
                            img_buf = io.BytesIO()
                            fig.savefig(img_buf, format='png', dpi=150, bbox_inches='tight')
                            img_buf.seek(0)
                            c.drawImage(ImageReader(img_buf), 50, y_pos - 280, width=500, height=260)
                            plt.close(fig)

                    # 상품별 분석
                    if any('상품' in name for name in sheet_names):
                        product_sheet = next((name for name in sheet_names if '상품' in name), None)
                        if product_sheet:
                            df_product, month_cols = analyze_product_detail(sheets_data[product_sheet].copy())

                            c.showPage()
                            try:
                                c.setFont('Malgun', 18)
                            except:
                                c.setFont('Helvetica-Bold', 18)
                            c.drawString(50, height - 50, "3. 상품별 판매 분석")

                            y_pos = height - 100
                            fig = create_product_chart_1(df_product, month_cols)
                            img_buf = io.BytesIO()
                            fig.savefig(img_buf, format='png', dpi=150, bbox_inches='tight')
                            img_buf.seek(0)
                            c.drawImage(ImageReader(img_buf), 50, y_pos - 280, width=500, height=260)
                            plt.close(fig)

                    c.save()
                    pdf_file = pdf_buffer.getvalue()

                st.download_button(
                    label="📕 PDF 리포트 다운로드",
                    data=pdf_file,
                    file_name=f"sales_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"❌ PDF 생성 중 오류: {str(e)}")

    except Exception as e:
        st.error(f"❌ 파일 처리 중 오류가 발생했습니다: {str(e)}")
        st.info("Excel 파일 형식을 확인해주세요.")

else:
    st.info("👆 Excel 파일을 업로드하여 시작하세요!")

# 사이드바
with st.sidebar:
    st.markdown("## ℹ️ 정보")
    st.markdown("""
    **매출 분석 리포트 생성기**

    **다중 시트 지원:**
    - 월별매출
    - 채널별매출
    - 상품상세

    모든 시트가 자동으로 분석되어
    종합 리포트가 생성됩니다.

    ---

    **생성되는 차트:**
    - 월별 매출 추이
    - 제품별 매출 분석
    - 채널별 매출 비교
    - 상품별 판매량 추이
    - 카테고리별 비중
    """)

    st.markdown("---")
    st.markdown("Made with ❤️ using Streamlit")
