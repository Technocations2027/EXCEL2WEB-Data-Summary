# app.py
 
import streamlit as st
import pandas as pd
import plotly.express as px
 
st.set_page_config(page_title="Excel Data Summary Web App")
 
st.title("Excel File Analyzer")
 
st.markdown("""
**Instructions:**  
Upload any Excel (.xlsx) file. This tool will:
- Let you select a sheet
- Show a preview and file summary
- Display column data types and unique values
- Provide summary statistics for numeric columns
- Display interactive boxplots and identify statistical outliers
 
---
""")
 
uploaded_file = st.file_uploader("Upload an Excel file", type=["xlsx"])
 
if uploaded_file:
    xls = pd.ExcelFile(uploaded_file)
    sheet_names = xls.sheet_names
    sheet = st.selectbox("Select a sheet", sheet_names)
    df = pd.read_excel(uploaded_file, sheet_name=sheet)
 
    df.columns = df.columns.str.strip()
 
    # Format any column with "date" in its name, e.g. "20231215" -> "2023-12-15"
    for col in df.columns:
        if "date" in col.lower():
            try:
                # Convert to string, pad with zeros if needed, then parse
                df[col] = df[col].astype(str).str.zfill(8)
                parsed = pd.to_datetime(df[col], format='%Y%m%d', errors='coerce')
                df[col] = parsed.dt.strftime('%Y-%m-%d').fillna('')
            except Exception as e:
                st.warning(f"{col} parse error: {e}")
 
    st.subheader("Sheet Preview")
    st.dataframe(df.head(20))
 
    st.subheader("File Summary")
    st.write(f"Rows: {df.shape[0]}")
    st.write(f"Columns: {df.shape[1]}")
    st.write("Column Names:", df.columns.tolist())
 
    numeric_cols = df.select_dtypes(include='number').columns.tolist()
    if numeric_cols:
        st.subheader("Summary Statistics (Numeric Columns)")
        st.dataframe(df[numeric_cols].describe())
 
    if numeric_cols:
        st.subheader("Histogram (Numeric Columns)")
        selected_hist_col = st.selectbox("Select a numeric column for histogram", numeric_cols)
        fig = px.histogram(df, x=selected_hist_col, nbins=30, title=f"Histogram of {selected_hist_col}")
        st.plotly_chart(fig, use_container_width=True)
 
    # Interactive boxplot and outlier detection
    if numeric_cols:
        st.subheader("Boxplot & Outlier Detection")
        selected_col = st.selectbox("Select a numeric column for boxplot/outlier analysis", numeric_cols)
 
        fig = px.box(df, y=selected_col, points="all", title=f"Boxplot of {selected_col}")
        st.plotly_chart(fig, use_container_width=True)
 
        col_data = df[selected_col].dropna()
        q1 = col_data.quantile(0.25)
        q3 = col_data.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = df[(df[selected_col] < lower) | (df[selected_col] > upper)]
 
        st.markdown(f"**Outliers in `{selected_col}`:**")
        st.write(f"{outliers.shape[0]} out of {df.shape[0]} rows")
        if not outliers.empty:
            st.dataframe(outliers[[selected_col]])
 
else:
    st.info("Upload an Excel file to get started.")