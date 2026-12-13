import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

year = 2024
df = pd.DataFrame()
for month in range(7,10):
    dfTemp = pd.read_csv(f'fires/{year}-0{month}-fires')
    df = pd.concat([df, dfTemp], ignore_index=True)


