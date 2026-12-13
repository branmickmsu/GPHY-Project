# GPHY-Project

Th fundamental goal of this project is to develop an algorithm to determine the age of smoke observed by an AERONET observation station using fire satellite observations and wind weather reanalysis. Commentary on the state of the project, methods, further description of the datasets, and citations are located in the (name pdf file).

# Files
## requirements.txt
Python requirements to run the code
## aeronet_data
AERONET data from the summers of 2019-2026 as downloaded from the AERONET site.
## fires
csv lists of major fires from the summer of 2024 as preprocessed by my code. Original fire data is taken from 'MODIS Thermal Anomalies/Fire Daily'.
## wind
csv of North American wind data by month from the summer of 2024 as preprocessed by my code. Original fire data is taken from 'ERA5 monthly averaged data on pressure levels from 1940 to present'.
# code
## aeroNet.py
Loads AERONET files and plots the aerosol optical depth by year. 
## era5.ipynb
Streams 'ERA5 monthly averaged data on pressure levels from 1940 to present' and downloads the data.
## fireAnomolies.ipynb
## fireAnomoliesWithWind.ipynb
## fires.py
## plotFires.py
## wind.ipynb

