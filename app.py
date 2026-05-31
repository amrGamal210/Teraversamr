import streamlit as st
import pandas as pd
import numpy as np
import io
import re

# 1. إعدادات الصفحة الاحترافية
st.set_page_config(
    page_title="Surveying Traverse Pro | Eng. Amr Gamal", 
    page_icon="👑", 
    layout="centered"
)

# 2. اللمسات السحرية: خلفية نيون مساحية متحركة متوافقة مع كل المتصفحات + الفوتر بالواتساب
st.markdown("""
    <style>
    /* خلفية نيون متحركة وشبكة هندسية مضمونة */
    .stApp {
        background-color: #0a0f0b;
        background-image: 
            linear-gradient(rgba(0, 255, 102, 0.05) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 255, 102, 0.05) 1px, transparent 1px);
        background-size: 30px 30px;
        color: #E5E9E6;
        animation: gridMove 20s linear infinite;
    }
    
    @keyframes gridMove {
        0% { background-position: 0 0; }
        100% { background-position: 30px 60px; }
    }
    
    /* ستايل العناوين بالنيون المشع */
    h1 {
        color: #00FF66 !important;
        font-family: 'Segoe UI', Arial, sans-serif;
        text-shadow: 0px 0px 15px rgba(0, 255, 102, 0.7), 0px 0px 30px rgba(0, 255, 102, 0.3) !important;
        text-align: center;
        font-weight: 900 !important;
    }
    h2, h3 {
        color: #00FF66 !important;
        text-shadow: 0px 0px 10px rgba(0, 255, 102, 0.4) !important;
    }
    
    /* لمسة حواف نيون فسفوري للقوائم والجداول وخانات الإدخال */
    div[data-baseweb="select"], div[data-baseweb="input"], .stDataFrame, div[data-testid="stFileUploader"] {
        border: 1px solid #00FF66 !important;
        box-shadow: 0px 0px 15px rgba(0, 255, 102, 0.2) !important;
        border-radius: 12px !important;
        background-color: rgba(10, 15, 10, 0.9) !important;
    }
    
    /* تخصيص زرار الحساب الأخضر المتوهج */
    .stButton>button {
        background: linear-gradient(135deg, #00FF66, #009933) !important;
        color: #050505 !important;
        border-radius: 12px !important;
        border: none !important;
        font-weight: bold !important;
        font-size: 16px !important;
        padding: 12px 24px !important;
        box-shadow: 0 4px 20px rgba(0, 255, 102, 0.4);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 6px 30px #00FF66 !important;
    }
    
    /* كروت نتائج نيون ذهبي */
    div[data-testid="stMetric"] {
        background: rgba(15, 20, 15, 0.9) !important;
        border: 1px solid #FFCC00 !important;
        box-shadow: 0px 0px 15px rgba(255, 204, 0, 0.2) !important;
        padding: 15px !important;
        border-radius: 12px !important;
    }
    div[data-testid="stMetricValue"] {
        color: #FFCC00 !important;
        text-shadow: 0px 0px 10px rgba(255, 204, 0, 0.5);
    }
    
    /* تصميم الفوتر الملكي مع زرار الواتساب المضيء */
    .footer {
        position: relative;
        width: 100%;
        background: rgba(5, 10, 5, 0.95);
        color: #889988;
        text-align: center;
        padding: 25px 0;
        font-size: 14px;
        border-top: 2px solid #00FF66;
        margin-top: 70px;
        border-radius: 20px 20px 0 0;
        box-shadow: 0px -10px 25px rgba(0, 255, 102, 0.1);
    }
    .whatsapp-btn {
        display: inline-flex;
        align-items: center;
        background-color: #25D366;
        color: white !important;
        padding: 8px 16px;
        border-radius: 50px;
        text-decoration: none !important;
        font-weight: bold;
        margin-top: 10px;
        box-shadow: 0px 0px 15px rgba(37, 211, 102, 0.5);
        transition: 0.3s;
    }
    .whatsapp-btn:hover {
        transform: scale(1.05);
        box-shadow: 0px 0px 25px #25D366;
    }
    .whatsapp-icon {
        width: 20px;
        height: 20px;
        margin-left: 8px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- دالة المعالجة الفائقة والقاطعة لأي نوع ملف (SDR / TXT) ---
def super_parse_file(file_bytes):
    points = []
    try:
        lines = file_bytes.decode("utf-8").splitlines()
    except:
        lines = file_bytes.decode("latin-1").splitlines()
        
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith("08KI"):
            parts = re.split(r'\s+', line)
            sub_parts = [p for p in parts if p and not p.startswith("08KI")]
            if len(sub_parts) >= 4:
                try:
                    points.append({
                        "Point_ID": sub_parts[0],
                        "Easting": float(sub_parts[1]),
                        "Northing": float(sub_parts[2]),
                        "Elevation": float(sub_parts[3]),
                        "Code": sub_parts[4] if len(sub_parts) > 4 else "ST"
                    })
                    continue
                except:
                    pass
                    
        numbers = re.findall(r"[-+]?\d*\.\d+|\d+", line)
        if len(numbers) >= 3 and any("." in n for n in numbers):
            try:
                pt_id = f"P_{len(points)+1}"
                letters = re.findall(r'[a-zA-Z0-9_]+', line)
                if letters and not letters[0].replace('.','').isdigit():
                    pt_id = letters[0]
                
                floats = [float(n) for n in numbers]
                if len(floats) >= 3:
                    points.append({
                        "Point_ID": pt_id,
                        "Easting": floats[0] if floats[0] > floats[2] else floats[1],
                        "Northing": floats[1] if floats[0] > floats[2] else floats[0],
                        "Elevation": floats[2],
                        "Code": "ST"
                    })
            except:
                continue

    if not points:
        try:
            return pd.read_csv(io.StringIO(file_bytes.decode('utf-8')))
        except:
            try:
                return pd.read_csv(io.StringIO(file_bytes.decode('utf-8')), sep='\t')
            except:
                return pd.DataFrame()
                
    return pd.DataFrame(points)

# --- واجهة المستخدم الأساسية ---

st.title("👑 SURVEYING TRAVERSE PRO")
st.markdown("<p style='text-align: center; color: #00FF66; font-size: 18px; font-weight: bold;'>PREMIUM EDITION • DEVELOPED FOR ENG. AMR GAMAL</p>", unsafe_allow_html=True)
st.divider()

uploaded_file = st.file_uploader("📂 اسحب وأفلت ملف الترافيرس هنا (SDR, TXT, CSV)", type=["csv", "txt", "sdr"])

if uploaded_file is not None:
    try:
        file_bytes = uploaded_file.read()
        df = super_parse_file(file_bytes)
            
        if df.empty:
            st.error("❌ عذراً، لم نتمكن من استخراج بيانات صالحة من الملف. تأكد من صيغته.")
        else:
            rename_dict = {}
            for col in df.columns:
                if col.lower() in ['easting', 'e', 'east']: rename_dict[col] = 'Easting'
                elif col.lower() in ['northing', 'n', 'north']: rename_dict[col] = 'Northing'
                elif col.lower() in ['elevation', 'z', 'elev']: rename_dict[col] = 'Elevation'
                elif col.lower() in ['point_id', 'id', 'pt_id', 'pt']: rename_dict[col] = 'Point_ID'
                elif col.lower() in ['code', 'desc']: rename_dict[col] = 'Code'
            df = df.rename(columns=rename_dict)
            
            if 'Easting' not in df.columns and df.shape[1] >= 3:
                if df.shape[1] == 3:
                    df.columns = ['Easting', 'Northing', 'Elevation']
                elif df.shape[1] >= 4:
                    df.columns = ['Point_ID', 'Easting', 'Northing', 'Elevation'] + list(df.columns[4:])

            st.success(f"⚡ تم قراءة عدد ({len(df)}) نقطة مساحية بنجاح بنظام الفلترة الفائق!")
            st.dataframe(df)
            
            st.divider()
            
            project_class = st.selectbox(
                "🎯 اختر رتبة الدقة المطلوبة للمشروع بحسب المواصفات الفنية:",
                options=["الدرجة الثالثة (شغل موقع ومباني عادي 1:5,000)", "الدرجة الثانية (منشآت وطرق رئيسية 1:10,000)", "الدرجة الأولى (مشاريع كبرى وأنفاق 1:25,000)"]
            )

            limit = 5000
            if "1:10,000" in project_class: limit = 10000
            elif "1:25,000" in project_class: limit = 25000
            
            st.subheader("📍 إحداثيات نقطة القفل المعتمدة من الاستشاري (Target Control Point):")
            col1, col2, col3 = st.columns(3)
            with col1: target_E = st.number_input("Target Easting (E)", value=0.0, format="%.3f")
            with col2: target_N = st.number_input("Target Northing (N)", value=0.0, format="%.3f")
            with col3: target_Z = st.number_input("Target Elevation (Z)", value=0.0, format="%.3f")
                
            st.divider()
            
            if 'Easting' in df.columns and 'Northing' in df.columns:
                if st.button("🚀 احسب وصحح الترافيرس الآن بـ (Bowditch Rule)"):
                    df['Distance'] = 0.0
                    for i in range(1, len(df)):
                        dE = df['Easting'].iloc[i] - df['Easting'].iloc[i-1]
                        dN = df['Northing'].iloc[i] - df['Northing'].iloc[i-1]
                        df.at[i, 'Distance'] = np.sqrt(dE**2 + dN**2)
                    
                    total_perimeter = df['Distance'].sum()
                    df['Cumulative_Dist'] = df['Distance'].cumsum()
                    
                    last_E = df['Easting'].iloc[-1]
                    last_N = df['Northing'].iloc[-1]
                    last_Z = df['Elevation'].iloc[-1] if 'Elevation' in df.columns else 0.0
                    
                    error_E = last_E - target_E
                    error_N = last_N - target_N
                    error_Z = last_Z - target_Z
                    linear_error = np.sqrt(error_E**2 + error_N**2)
                    
                    if linear_error > 0:
                        precision_x = int(round(total_perimeter / linear_error))
                        precision_string = f"1 : {precision_x:,}"
                    else:
                        precision_x = float('inf')
                        precision_string = "1 : ∞"
                    
                    st.subheader("📉 نتائج تحليل أخطاء القفل الضلعي والعمودي:")
                    res_col1, res_col2 = st.columns(2)
                    with res_col1:
                        st.metric(label="الخطأ في الـ Easting (ΔE)", value=f"{error_E:.3f} متر")
                        st.metric(label="الخطأ في الـ Northing (ΔN)", value=f"{error_N:.3f} متر")
                    with res_col2:
                        st.metric(label="الخطأ في المنسوب (ΔZ)", value=f"{error_Z:.3f} متر")
                        st.metric(label="نسبة دقة الترافيرس الفعلية", value=precision_string)
                    
                    st.markdown(f"<h3 style='text-align: center; color: #FFCC00 !important;'>خطأ القفل الكلي: {linear_error:.3f} متر</h3>", unsafe_allow_html=True)
                    
                    if precision_x >= limit:
                        st.success("🎉 الشغل مـقـبـول هندسياً ومطابق للمواصفات الفنية المعتمدة!")
                    else:
                        st.error("🚨 الشغل مـرفـوض! دقة الرفع أقل من الحد المسموح به للمشروع.")
                    
                    df['Corrected_Easting'] = df['Easting'] - (df['Cumulative_Dist'] / total_perimeter) * error_E
                    df['Corrected_Northing'] = df['Northing'] - (df['Cumulative_Dist'] / total_perimeter) * error_N
                    
                    st.subheader("✅ جدول الإحداثيات المصححة النهائية المعتمدة:")
                    show_cols = []
                    if 'Point_ID' in df.columns: show_cols.append('Point_ID')
                    show_cols.extend(['Corrected_Easting', 'Corrected_Northing'])
                    if 'Elevation' in df.columns: 
                        df['Corrected_Elevation'] = df['Elevation'] - (df['Cumulative_Dist'] / total_perimeter) * error_Z
                        show_cols.append('Corrected_Elevation')
                    if 'Code' in df.columns: show_cols.append('Code')
                    
                    final_df = df[show_cols].copy()
                    final_df.columns = [col.replace('Corrected_', '') for col in final_df.columns]
                    st.dataframe(final_df)
                    
                    buffer = io.BytesIO()
                    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
                        final_df.to_excel(writer, index=False, sheet_name='Corrected_Data')
                    st.download_button(
                        label="📥 تحميل ورقة البيانات المصححة المعتمدة (Excel)",
                        data=buffer.getvalue(),
                        file_name="Final_Corrected_Traverse.xlsx",
                        mime="application/vnd.ms-excel"
                    )
            else:
                st.error("❌ عذراً، لم نجد أعمدة الإحداثيات الأساسية في الملف المرفوع.")
    except Exception as e:
        st.error(f"حدث خطأ داخلي في معالجة البيانات: {e}")

# --- شريط حقوق الملكية الملكي مع لوجو ورابط واتساب مباشر للمهندس عمرو جمال ---
st.markdown("""
    <div class='footer'>
        <p>🏗️ <b>Surveying Traverse Pro</b> | صُمم هذا البرنامج بأعلى معايير الدقة والجمالية لأعمال المساحة الفنية</p>
        <p>جميع الحقوق محفوظة © 2026 للمهندس <a href='https://github.com/AmrGamalAwad' target='_blank'>عمرو جمال عوض</a> 👑</p>
        <a href='https://wa.me/201033873551' target='_blank' class='whatsapp-btn'>
            <span>تواصل عبر الواتساب: 01033873551</span>
            <img class='whatsapp-icon' src='https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg' alt='WhatsApp'>
        </a>
    </div>
    """, unsafe_allow_html=True)
