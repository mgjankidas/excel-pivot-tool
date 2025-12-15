import streamlit as st
import pandas as pd
import io

# 1. Title and Layout
st.set_page_config(page_title="My Excel Builder", layout="wide")
st.title("📊 CSV/Excel to Custom Pivot Builder")
st.markdown("Upload a file, choose your columns, and download the report.")

# 2. File Upload Section
uploaded_file = st.file_uploader("Upload your CSV or Excel file here", type=['csv', 'xlsx'])

if uploaded_file:
    # Read the file
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        st.write("### Data Preview (First 5 Rows)")
        st.dataframe(df.head())

        # 3. Sidebar: User Requirements
        st.sidebar.header("1. Build Your Report")
        
        # Get list of all column names from the uploaded file
        all_columns = df.columns.tolist()

        # Input: Choose the "Index" (Rows)
        index_col = st.sidebar.selectbox("Group By (Rows)", all_columns)
        
        # Input: Choose the "Values" (Numbers to calculate)
        value_cols = st.sidebar.multiselect("Values (Columns to Calculate)", all_columns)
        
        # Input: Choose the Math function
        math_options = {'Sum': 'sum', 'Count': 'count', 'Average': 'mean', 'Min': 'min', 'Max': 'max'}
        selected_math = st.sidebar.selectbox("Calculation Method", list(math_options.keys()))

        # 4. Process and Output
        if st.sidebar.button("Generate Report"):
            if not value_cols:
                st.error("Please select at least one Value column!")
            else:
                # Create the Pivot Table
                pivot_df = pd.pivot_table(
                    df, 
                    index=[index_col], 
                    values=value_cols, 
                    aggfunc=math_options[selected_math]
                ).reset_index()

                st.success("Report Generated!")
                st.write("### Final Report")
                st.dataframe(pivot_df)

                # Prepare Excel Download
                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
                    pivot_df.to_excel(writer, index=False, sheet_name='Summary')
                
                # Download Button
                st.download_button(
                    label="📥 Download Excel File",
                    data=buffer.getvalue(),
                    file_name="my_custom_report.xlsx",
                    mime="application/vnd.ms-excel"
                )
    except Exception as e:
        st.error(f"An error occurred: {e}")