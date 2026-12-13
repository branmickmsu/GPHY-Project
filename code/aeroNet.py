import pandas as pd
from scipy.integrate import quad
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import matplotlib.dates as mdates


def read_aeronet_level1(filepath):
  df = pd.read_csv(
      filepath,
      skiprows=6,
      na_values=['N/A', -999, -999.0],  # handle missing values
      low_memory=False,
  )

  df.dropna(how='all', axis=0, inplace=True)
  df.dropna(how='all', axis=1, inplace=True)

  return df

pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)

files = [
  # r"C:\Users\bmick\Desktop\0.GeoPy\code\Project\aeronet_data\20190501_20191031_Bozeman.lev15",
  # r"C:\Users\bmick\Desktop\0.GeoPy\code\Project\aeronet_data\20200501_20201031_Bozeman.lev15",
  # r"C:\Users\bmick\Desktop\0.GeoPy\code\Project\aeronet_data\20210501_20211031_Bozeman.lev15",
  # r"C:\Users\bmick\Desktop\0.GeoPy\code\Project\aeronet_data\20230501_20231031_Bozeman.lev15",
  r"C:\Users\bmick\Desktop\0.GeoPy\code\Project\aeronet_data\20240501_20241031_Bozeman.lev15",
  r"C:\Users\bmick\Desktop\0.GeoPy\code\Project\aeronet_data\20250501_20251031_Bozeman.lev15",
  r"C:\Users\bmick\Desktop\0.GeoPy\code\Project\aeronet_data\20260501_20261031_Bozeman.lev15"
]

for fileName in files:
  df1 = read_aeronet_level1(fileName)

  df = df1[['Date(dd:mm:yyyy)','AOD_500nm']]
  df['Date'] = pd.to_datetime(df['Date(dd:mm:yyyy)'], format='%d:%m:%Y')
  fig, ax = plt.subplots(figsize=(8, 4))
  ax.plot(df['Date'],df['AOD_500nm'])
  year = df['Date'][1].year



  ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d, %Y"))
  ax.xaxis.set_major_locator(mdates.MonthLocator())
  fig.autofmt_xdate()
  plt.ylabel('AOD 500nm (mm)')
  plt.title(f'{year} Optical Depth')
  plt.tight_layout()
plt.show()
