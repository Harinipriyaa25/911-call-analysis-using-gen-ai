import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --------------------------
# Stage 0: Load dataset
# --------------------------
df = pd.read_csv('911_calls.csv')

# Automatically detect ZIP column
zip_columns = [col for col in df.columns if 'zip' in col.lower()]
if not zip_columns:
    raise ValueError("No ZIP column found in dataset")
zip_col = zip_columns[0]
df[zip_col] = df[zip_col].fillna(-1)

# Township column
township_columns = [col for col in df.columns if 'twp' in col.lower() or 'township' in col.lower()]
if not township_columns:
    raise ValueError("No township column found in dataset")
twp_col = township_columns[0]

# Timestamp column
time_columns = [col for col in df.columns if 'time' in col.lower()]
if not time_columns:
    raise ValueError("No timestamp column found in dataset")
time_col = time_columns[0]
df[time_col] = pd.to_datetime(df[time_col])

# Add Hour, DayOfWeek, Month
df['Hour'] = df[time_col].dt.hour
df['DayOfWeek'] = df[time_col].dt.dayofweek
df['Month'] = df[time_col].dt.month

# --------------------------
# Stage 1: Top ZIP & Township
# --------------------------
top_zip = df[zip_col].value_counts().head(10).reset_index()
top_zip.columns = ['ZIP', 'Count']

top_township = df[twp_col].value_counts().head(10).reset_index()
top_township.columns = ['Township', 'Count']

# --------------------------
# Stage 2: Time trends
# --------------------------
calls_by_hour = df.groupby('Hour').size().reset_index(name='Count')
calls_by_day = df.groupby('DayOfWeek').size().reset_index(name='Count')
calls_by_day['DayOfWeek'] = calls_by_day['DayOfWeek'].map(
    {0: 'Mon', 1: 'Tue', 2: 'Wed', 3: 'Thu', 4: 'Fri', 5: 'Sat', 6: 'Sun'})
peak_hour = calls_by_hour.loc[calls_by_hour['Count'].idxmax(), 'Hour']

# --------------------------
# Stage 5: Call Reason Analysis
# --------------------------
df['Reason'] = df['title'].apply(lambda x: x.split(':')[0] if pd.notnull(x) else 'Unknown')

reason_counts = df['Reason'].value_counts().reset_index()
reason_counts.columns = ['Reason', 'Count']
top_reasons = reason_counts.head(10)

reason_zip = df.groupby([zip_col, 'Reason']).size().reset_index(name='Count')
top_reason_per_zip = reason_zip.sort_values([zip_col, 'Count'], ascending=[True, False]).groupby(zip_col).head(3)

reason_twp = df.groupby([twp_col, 'Reason']).size().reset_index(name='Count')
top_reason_per_twp = reason_twp.sort_values([twp_col, 'Count'], ascending=[True, False]).groupby(twp_col).head(3)

reason_hour = df.groupby(['Hour', 'Reason']).size().reset_index(name='Count')
reason_day = df.groupby(['DayOfWeek', 'Reason']).size().reset_index(name='Count')
reason_day['DayOfWeek'] = reason_day['DayOfWeek'].map(
    {0: 'Mon', 1: 'Tue', 2: 'Wed', 3: 'Thu', 4: 'Fri', 5: 'Sat', 6: 'Sun'})

# --------------------------
# Stage 6: Temporal Analysis
# --------------------------
calls_by_month = df.groupby('Month').size().reset_index(name='Count')

# Identify peaks and lows
peak_hour = calls_by_hour.loc[calls_by_hour['Count'].idxmax(), 'Hour']
low_hour = calls_by_hour.loc[calls_by_hour['Count'].idxmin(), 'Hour']

peak_day = calls_by_day.loc[calls_by_day['Count'].idxmax(), 'DayOfWeek']
low_day = calls_by_day.loc[calls_by_day['Count'].idxmin(), 'DayOfWeek']

peak_month = calls_by_month.loc[calls_by_month['Count'].idxmax(), 'Month']
low_month = calls_by_month.loc[calls_by_month['Count'].idxmin(), 'Month']

print(f"Peak hour: {peak_hour}, Lowest hour: {low_hour}")
print(f"Peak day: {peak_day}, Lowest day: {low_day}")
print(f"Peak month: {peak_month}, Lowest month: {low_month}")

# --------------------------
# Stage 3 & 4: Save to Excel and Charts
# --------------------------
excel_file = '911_analysis.xlsx'
os.makedirs('plots', exist_ok=True)

with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:
    # Data Tables
    top_zip.to_excel(writer, sheet_name='Data Tables', startrow=0, index=False)
    top_township.to_excel(writer, sheet_name='Data Tables', startrow=15, index=False)
    calls_by_hour.to_excel(writer, sheet_name='Data Tables', startrow=30, index=False)
    calls_by_day.to_excel(writer, sheet_name='Data Tables', startrow=50, index=False)
    reason_counts.to_excel(writer, sheet_name='Data Tables', startrow=70, index=False)
    top_reason_per_zip.to_excel(writer, sheet_name='Data Tables', startrow=90, index=False)
    top_reason_per_twp.to_excel(writer, sheet_name='Data Tables', startrow=120, index=False)
    calls_by_month.to_excel(writer, sheet_name='Data Tables', startrow=150, index=False)

    # Charts
    workbook = writer.book
    chart_sheet = workbook.add_worksheet('Charts')


    def plot_and_insert(df_plot, x_col, y_col, title, filename, row):
        plt.figure(figsize=(8, 5))
        sns.barplot(x=y_col, y=x_col, data=df_plot)
        plt.title(title)
        plt.tight_layout()
        plt.savefig(filename)
        plt.close()
        chart_sheet.insert_image(row, 0, filename)


    # Stage 2 charts
    plot_and_insert(calls_by_hour, 'Hour', 'Count', 'Calls by Hour', 'plots/calls_by_hour.png', 0)
    plot_and_insert(calls_by_day, 'DayOfWeek', 'Count', 'Calls by Day of Week', 'plots/calls_by_day.png', 20)
    plot_and_insert(top_zip, 'ZIP', 'Count', 'Top 10 ZIP Codes', 'plots/top_zip.png', 40)
    plot_and_insert(top_township, 'Township', 'Count', 'Top 10 Townships', 'plots/top_township.png', 60)

    # Stage 5 charts
    plot_and_insert(top_reasons, 'Reason', 'Count', 'Top 10 Call Reasons', 'plots/top_reasons.png', 80)

    # Stage 6 charts
    plot_and_insert(calls_by_month, 'Month', 'Count', 'Calls by Month', 'plots/calls_by_month.png', 100)

print(f"Analysis complete. Excel file saved as {excel_file}")
