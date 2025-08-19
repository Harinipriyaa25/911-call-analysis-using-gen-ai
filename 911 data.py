import pandas as pd
from sklearn.preprocessing import StandardScaler

# 1. Load dataset
df = pd.read_csv("911_calls.csv")

print("\n=== First 5 Rows ===")
print(df.head())

print("\n=== Dataset Info ===")
print(df.info())

# 2. Convert 'timeStamp' to datetime
df['timeStamp'] = pd.to_datetime(df['timeStamp'])

# Extract useful time features
df['Hour'] = df['timeStamp'].dt.hour
df['DayOfWeek'] = df['timeStamp'].dt.day_name()
df['Month'] = df['timeStamp'].dt.month

# 3. Handle missing values
# Fill missing ZIP codes with a placeholder (or drop if small amount)
df['zip'] = df['zip'].fillna(-1)

# Fill missing Township values with 'Unknown'
df['twp'] = df['twp'].fillna('Unknown')

# 4. Check unique categorical values
print("\n=== Unique Township Count ===")
print(df['twp'].nunique())

print("\n=== Sample Townships ===")
print(df['twp'].unique()[:10])  # first 10 unique values

print("\n=== Unique Titles Count ===")
print(df['title'].nunique())

# 5. Validate numeric ranges for coordinates
print("\n=== Coordinate Range Check ===")
print("Latitude Range:", df['lat'].min(), "to", df['lat'].max())
print("Longitude Range:", df['lng'].min(), "to", df['lng'].max())

# Optional: filter to Montgomery County plausible ranges
df = df[(df['lat'] >= 39) & (df['lat'] <= 41)]
df = df[(df['lng'] >= -76) & (df['lng'] <= -74)]

# 6. Standardize coordinates for ML models
scaler = StandardScaler()
df[['lat_scaled', 'lng_scaled']] = scaler.fit_transform(df[['lat', 'lng']])

# 7. Save cleaned data
df.to_csv("911_cleaned_full.csv", index=False)
print("\n✅ Data cleaning complete. Saved as '911_cleaned_full.csv'")

