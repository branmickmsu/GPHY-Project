# GPHY-Project

The fundamental goal of this project is to develop an algorithm to determine the age of smoke observed by an AERONET observation station using fire satellite observations and wind weather reanalysis. Commentary on the state of the project, methods, further description of the datasets, and citations are located in Mickelson_Project_Report.pdf.

### To run this code:
Most data is already available. However, the 'ERA5 monthly averaged data on pressure levels from 1940 to present' files are too large to upload to github (even when zipped). To run files that depend on ERA5 data, the era5.ipynb must be run first to download the data. This will take a considerable amount of time but less than an hour. It should be expected that all code has absolute paths that should be updated for the user's machine. 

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
Loads fire data from files in '\fires' for a fire season for a single year. Analysis on the size, location, and duration of the fires is plotted on a map of North America
## fireAnomoliesWithWind.ipynb
Loads fire data from files in '\fires' for a fire season for a single year. Analysis on the size, location, and duration of the fires is plotted on a map of North America by month. The average wind path is loaded from files in '\wind' and plotted by month. This streamline terminates at Bozeman, MT. Additional analysis is performed to inspect the distance from a fire to the streamline.
## fires.py
Streams 'MODIS Thermal Anomalies/Fire Daily' from planetary-computer. Fires are identified in the fire-mask. Some filtering is performed to only inspect major fires. Daily fire observations are collated and then combined such that a single fire can be identified across multiple days. The individual fires and their durations are saved to '\fires'.
## wind.ipynb
Loads 'ERA5 monthly averaged data on pressure levels from 1940 to present'. Treating the wind components as a velocity field, the average wind path to Bozeman, MT is determined by integrating backwards for each month during the fire season. The lat/lon coordinates defining this path are saved to csv files in '\wind'.

