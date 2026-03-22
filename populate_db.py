import sqlite3
import pandas as pd
from db import DB_PATH

conn = sqlite3.connect(DB_PATH)
df = pd.read_csv("dataset/Schemes.csv")

df.to_sql("schemes", conn, if_exists="replace", index=False)
conn.close()
print("Schemes table populated!")