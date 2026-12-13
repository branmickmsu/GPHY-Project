import planetary_computer
import pystac_client
import rioxarray  # noqa: F401
import xarray as xr
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import os
import matplotlib.colors as mcolors
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import pandas as pd
import cv2
from tqdm import tqdm
import geodatasets
import geopandas as gpd
import cdsapi

os.chdir(r"C:\Users\bmick\Desktop\0.GeoPy\code\Project")
EARTH_RADIUS_KM = 6371.0

# loop over months to obtain modis fire data
for month in range(5,10):

    catalog = pystac_client.Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1",
        modifier=planetary_computer.sign_inplace,
    )
    year = 2024
    print(month)

    collection = "modis-14A1-061"
    search = catalog.search(
        collections=[collection],
        datetime=f"{year}-0{month}-01/{year}-0{month}-01",
        # Optional bounding box: [min_lon, min_lat, max_lon, max_lat]
        bbox=[-125, 25, -50, 65],
    )

    items = list(search.items())

    # create a dataset to hold fires as seen in dataset
    fires = pd.DataFrame(columns=['date', 'lat', 'lon', 'size'])

    dates = []
    lats = []
    lons = []
    sizes = []

    # loop over each array of fire data. The fire mask object has eight days of flyovers in the same locations at
    # 1 km resolution. Mask values 8 and 9 correspond to normal and high confidence respectively.
    # Only values of 8 and 9 are kept as 'fires.'
    # Groups of fire pixels next to each other are considered to be one fire. The average lat lon values are kept and
    # the average size is recorded. Single pixel thermal anamolies are ignored
    for ind in tqdm(range(len(items))):
        #load fire mask in rioxarray
        asset_href = items[ind].assets["FireMask"].href
        asset_key = "FireMask"
        ds = rioxarray.open_rasterio(asset_href)
        days_in_array = ds.attrs['Dates'].split()

        # loop through the 8 days in the array
        for num_day in range(8):
            curr_date = days_in_array[num_day]
            # check if array has at least one fire of high confidence
            if np.sum(ds.values == 9) > 0:

                # reproject to lat lon
                fire_day = ds.isel(band=num_day).rio.reproject("EPSG:4326")

                firenp = fire_day.to_numpy()

                # find fires
                binary_mask = np.where((firenp== 8) | (firenp == 9), 1, 0).astype(np.uint8)


                # get groups of fire pixels
                num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
                    binary_mask, connectivity=8, ltype=cv2.CV_32S
                )
                # check if fire pixel groups have more than one pixel
                # consider each group to be a single fire
                if len(centroids) > 1:
                    for i in range(len(centroids)-1):
                        j = i+1
                        if (stats[j, cv2.CC_STAT_AREA] > 1) and (fire_day.y.values[np.round(centroids[j][1]).astype(int)] > 30):
                            # add fire parameters to arrays
                            dates.append(curr_date)
                            sizes.append(stats[j, cv2.CC_STAT_AREA])
                            lons.append(fire_day.x.values[np.round(centroids[j][0]).astype(int)])
                            lats.append(fire_day.y.values[np.round(centroids[j][1]).astype(int)])
    # add arrays to df
    df = pd.DataFrame({'date':dates, 'lat':lats, 'lon':lons, 'size':sizes})





    EARTH_RADIUS_KM = 6371.0

    # This function loops through and collates multiple days of fire into single fires that have a start and end date
    # It checks distance and time to infer if the fires are the same fire
    # AI wrote the function (Gemini)
    def match_fires(
            df: pd.DataFrame,
            lat_col: str = "lat",
            lon_col: str = "lon",
            date_col: str = "date",
            size_col: str = "size",
            max_km: float = 5.0,
            max_days: int = 1,
            out_col: str = "fire_id",
            start_col: str = "start_date",
            end_col: str = "end_date",
            avg_lat_col: str = "avg_lat",
            avg_lon_col: str = "avg_lon",
            avg_size_col: str = "avg_size",
    ) -> pd.DataFrame:
        """Group fire rows into connected components and return one deduplicated row per fire_id."""
        has_size = size_col in df.columns
        dates = pd.to_datetime(df[date_col]).dt.normalize()

        cols_out = [out_col, start_col, end_col, avg_lat_col, avg_lon_col] + ([avg_size_col] if has_size else [])
        empty_df = pd.DataFrame({
            out_col: pd.Series(dtype="Int64"),
            start_col: pd.Series(dtype=dates.dtype),
            end_col: pd.Series(dtype=dates.dtype),
            avg_lat_col: pd.Series(dtype="float64"),
            avg_lon_col: pd.Series(dtype="float64"),
            **({avg_size_col: pd.Series(dtype="float64")} if has_size else {}),
        })[cols_out]

        if df.empty:
            return empty_df

        lats = df[lat_col].to_numpy(dtype=float)
        lons = df[lon_col].to_numpy(dtype=float)

        valid = np.isfinite(lats) & np.isfinite(lons) & dates.notna().to_numpy()
        if not np.any(valid):
            return empty_df

        v_idx = np.flatnonzero(valid)
        v_lats = lats[v_idx]
        v_lons = lons[v_idx]
        v_dates = dates.iloc[v_idx]
        v_days = v_dates.to_numpy(dtype="datetime64[D]").astype("int64")

        # Convert lat/lon (degrees) to 3D Cartesian coordinates on Earth (km)
        lat_rad = np.radians(v_lats)
        lon_rad = np.radians(v_lons)
        cos_lat = np.cos(lat_rad)
        coords_3d = np.column_stack([
            EARTH_RADIUS_KM * cos_lat * np.cos(lon_rad),
            EARTH_RADIUS_KM * cos_lat * np.sin(lon_rad),
            EARTH_RADIUS_KM * np.sin(lat_rad),
        ])

        # Straight-line chord radius corresponding to arc distance max_km (in radians)
        theta = max_km / EARTH_RADIUS_KM
        chord_r = 2.0 * EARTH_RADIUS_KM * np.sin(theta / 2.0)

        tree = cKDTree(coords_3d)
        pairs = tree.query_pairs(r=chord_r, output_type="ndarray")

        n = len(v_idx)
        if len(pairs) > 0:
            i, j = pairs[:, 0], pairs[:, 1]

            # Exact great-circle (Haversine) distance in km
            dlat = lat_rad[j] - lat_rad[i]
            dlon = lon_rad[j] - lon_rad[i]
            a = (
                    np.sin(dlat / 2.0) ** 2
                    + np.cos(lat_rad[i]) * np.cos(lat_rad[j]) * np.sin(dlon / 2.0) ** 2
            )
            gc_km = 2.0 * EARTH_RADIUS_KM * np.arcsin(np.minimum(1.0, np.sqrt(a)))
            day_gap = np.abs(v_days[i] - v_days[j])

            keep = (gc_km <= max_km) & (day_gap <= max_days)
            i, j = i[keep], j[keep]

            rows = np.concatenate([i, j])
            cols = np.concatenate([j, i])
            adj = csr_matrix((np.ones(len(rows), dtype=int), (rows, cols)), shape=(n, n))
            _, labels = connected_components(adj, directed=False, return_labels=True)
        else:
            labels = np.arange(n, dtype=int)

        fire_ids = labels + 1

        agg_data = {
            "_fire_id": fire_ids,
            "_date": v_dates.to_numpy(),
            "_lat": v_lats,
            "_lon": v_lons,
        }
        if has_size:
            agg_data["_size"] = pd.to_numeric(df.iloc[v_idx][size_col], errors="coerce").to_numpy(dtype=float)

        grp_df = pd.DataFrame(agg_data)

        summary = pd.DataFrame({
            out_col: pd.Series(sorted(grp_df["_fire_id"].unique()), dtype="Int64"),
        })
        span = grp_df.groupby("_fire_id")["_date"].agg(["min", "max"])
        means = grp_df.groupby("_fire_id")[["_lat", "_lon"]].mean()

        summary[start_col] = summary[out_col].map(span["min"]).to_numpy()
        summary[end_col] = summary[out_col].map(span["max"]).to_numpy()
        summary[avg_lat_col] = summary[out_col].map(means["_lat"]).to_numpy()
        summary[avg_lon_col] = summary[out_col].map(means["_lon"]).to_numpy()

        if has_size:
            size_means = grp_df.groupby("_fire_id")["_size"].mean()
            summary[avg_size_col] = summary[out_col].map(size_means).to_numpy()

        return summary[cols_out]

    newdf = match_fires(df, max_km=80.0, max_days=31)
    print(newdf.head())



    gdf = gpd.GeoDataFrame(
        newdf,
        geometry=gpd.points_from_xy(newdf["avg_lon"], newdf["avg_lat"]),
        crs="EPSG:4326",
    )


    # Load worldmap
    world = gpd.read_file(geodatasets.get_path("naturalearth.land"))#.to_crs("+proj=natearth")


    # drop all points over water using
    on_land_idx = gpd.sjoin(
        gdf_for_join, world[["geometry"]], how="inner", predicate="intersects"
    ).index.unique()
    gdf_land_only = gdf.loc[on_land_idx].copy()

    # save fire data as monthly files
    gdf_land_only.to_csv(f"fires/{year}-0{month}-fires.csv", index=False)

# lots of extra output from the planetary computer connection. This verifies that the code completed
print('end')
