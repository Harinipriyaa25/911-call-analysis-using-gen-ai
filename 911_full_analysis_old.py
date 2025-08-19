import pandas as pd
import matplotlib.pyplot as plt
import os

# --------------------------
# Stage 0: Load dataset
# --------------------------
df = pd.read_csv('911_calls.csv')

# Automatically detect ZIP column (common variations)
zip_columns = [col for col in df.columns if 'zip' in col.lower()]
if not zip_columns:
    raise ValueError("No ZIP column found in dataset")
zip_col = zip_columns[0]

# Fill missing ZIPs with -1
df[zip_col] = df[zip_col].fillna(-1)

# Convert timestamp to datetime
time_columns = [col for col in df.columns if 'time' in col.lower()]
if not time_columns:
    raise ValueError("No timestamp column found in dataset")
time_col = time_columns[0]

df[time_col] = pd.to_datetime(df[time_col])
df['Hour'] = df[time_col].dt.hour
df['DayOfWeek'] = df[time_col].dt.dayofweek
df['Month'] = df[time_col].dt.month

# --------------------------
# Stage 1: Top ZIP & Township
# --------------------------
# Detect township column
township_columns = [col for col in df.columns if 'twp' in col.lower() or 'township' in col.lower()]
if not township_columns:
    raise ValueError("No township column found in dataset")
twp_col = township_columns[0]

top_zip = df[zip_col].value_counts().head(10).reset_index()
top_zip.columns = ['ZIP', 'Count']

top_township = df[twp_col].value_counts().head(10).reset_index()
top_township.columns = ['Township', 'Count']

# --------------------------
# Stage 2: Time trends
# --------------------------
calls_by_hour = df.groupby('Hour').size().reset_index(name='Count')
calls_by_day = df.groupby('DayOfWeek').size().reset_index(name='Count')
calls_by_day['DayOfWeek'] = calls_by_day['DayOfWeek'].map({
    0:'Mon',1:'Tue',2:'Wed',3:'Thu',4:'Fri',5:'Sat',6:'Sun'
})

# Peak hour (hour with maximum calls)
peak_hour = calls_by_hour.loc[calls_by_hour['Count'].idxmax(), 'Hour']

# --------------------------
# Stage 3: Save tables to Excel
# --------------------------
excel_file = '911_analysis.xlsx'
with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:
    # Data Tables sheet
    top_zip.to_excel(writer, sheet_name='Data Tables', startrow=0, index=False)
    top_township.to_excel(writer, sheet_name='Data Tables', startrow=15, index=False)
    calls_by_hour.to_excel(writer, sheet_name='Data Tables', startrow=30, index=False)
    calls_by_day.to_excel(writer, sheet_name='Data Tables', startrow=50, index=False)

    # --------------------------
    # Stage 4: Save charts
    # --------------------------
    workbook  = writer.book
    chart_sheet = workbook.add_worksheet('Charts')

    # Function to save plot and insert
    def plot_and_insert(df_plot, x_col, y_col, title, filename, row):
        plt.figure(figsize=(8,5))
        plt.plot(df_plot[x_col], df_plot[y_col], marker='o')
        plt.title(title)
        plt.xlabel(x_col)
        plt.ylabel(y_col)
        plt.tight_layout()
        plt.savefig(filename)
        plt.close()
        chart_sheet.insert_image(row, 0, filename)

    os.makedirs('plots', exist_ok=True)

    plot_and_insert(calls_by_hour, 'Hour', 'Count', 'Calls by Hour', 'plots/calls_by_hour.png', 0)
    plot_and_insert(calls_by_day, 'DayOfWeek', 'Count', 'Calls by Day of Week', 'plots/calls_by_day.png', 20)
    plot_and_insert(top_zip, 'ZIP', 'Count', 'Top 10 ZIP Codes', 'plots/top_zip.png', 40)
    plot_and_insert(top_township, 'Township', 'Count', 'Top 10 Townships', 'plots/top_township.png', 60)

print(f"Analysis complete. Excel file saved as {excel_file}")
print(f"Peak hour for calls: {peak_hour}")

