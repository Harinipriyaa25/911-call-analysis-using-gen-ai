import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load cleaned data
df = pd.read_csv("911_cleaned_full.csv")

# If timeStamp is still a string, convert to datetime
df['timeStamp'] = pd.to_datetime(df['timeStamp'])

# Extract useful time info
df['Hour'] = df['timeStamp'].dt.hour
df['DayOfWeek'] = df['timeStamp'].dt.day_name()

# Extract emergency type from title
df['Category'] = df['title'].apply(lambda x: x.split(':')[0])

# --- Top 10 Zip Codes ---
top_zips = df['zip'].value_counts().head(10)
print("\n📍 Top 10 Zip Codes by Call Volume:")
print(top_zips)

plt.figure(figsize=(10, 6))
sns.barplot(x=top_zips.index.astype(str), y=top_zips.values, palette="viridis")
plt.title("Top 10 Zip Codes by 911 Calls")
plt.xlabel("Zip Code")
plt.ylabel("Number of Calls")
plt.show()

# --- Top 4 Townships ---
top_twp = df['twp'].value_counts().head(4)
print("\n🏘 Top 4 Townships by Call Volume:")
print(top_twp)

plt.figure(figsize=(8, 5))
sns.barplot(x=top_twp.index, y=top_twp.values, palette="magma")
plt.title("Top 4 Townships by 911 Calls")
plt.xlabel("Township")
plt.ylabel("Number of Calls")
plt.show()

# --- Patterns in Top Townships ---
top_twp_list = top_twp.index.tolist()
df_top_twp = df[df['twp'].isin(top_twp_list)]

plt.figure(figsize=(12, 6))
sns.countplot(data=df_top_twp, x="Hour", hue="twp", palette="tab10")
plt.title("911 Calls by Hour in Top 4 Townships")
plt.xlabel("Hour of Day")
plt.ylabel("Number of Calls")
plt.legend(title="Township")
plt.show()

# --- Emergency Type Distribution in Top Townships ---
plt.figure(figsize=(10, 6))
sns.countplot(data=df_top_twp, x="Category", hue="twp", palette="Set2")
plt.title("Emergency Types in Top 4 Townships")
plt.xlabel("Category")
plt.ylabel("Number of Calls")
plt.legend(title="Township")
plt.show()
