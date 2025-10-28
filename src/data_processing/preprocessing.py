import geopandas as gpd
from osgeo import gdal
import rasterio
import rasterio.mask
from dotenv import load_dotenv
import numpy as np
import os
os.environ['GDAL_USE_PROTOTYPES'] = 'YES'


from src import config

load_dotenv()


class Preprocessing:
    def __init__(self, district: str):
        self.district = district
        self.district_boundary = None
        self.clipped_inventory = None
        self.start()

    def start(self):
        self.load_boundry()
        self.configure_vector_data()
        self.configure_raster_data()
        print("loaded the GIS data")

    def load_boundry(self):
        """
        Loading the boundry data of the district
        :return: None
        """
        print("Loading Boundary data")
        boundary_path = config.BOUNDARIES_DIR / "geoBoundaries-IND-ADM2.shp"
        boundary_data = gpd.read_file(boundary_path)
        self.district_boundary = boundary_data[boundary_data["shapeName"] == self.district].to_crs(config.TARGET_CRS)
        if self.district_boundary.empty:
            raise ValueError(f"District '{self.district}' not found in boundary file.")
        self.district_boundary.to_file(config.INTERIM_DATA_DIR / f"{self.district}_boundary.shp")
        print("Loaded Boundary data")

    def configure_vector_data(self):
        """
        Clips the vector data according to the boundry data of the chosen district
        :return: None
        """
        print("Loading Inventory data")
        inventory_path = config.INVENTORY_DIR / "GeospatialMapsPackage-2" / "Landslide Point.shp"
        inventory_data = gpd.read_file(inventory_path).to_crs(config.TARGET_CRS)
        self.clipped_inventory = gpd.overlay(inventory_data, self.district_boundary, how='intersection')
        self.clipped_inventory.to_file(config.INTERIM_DATA_DIR / "clipped_inventory.shp")
        print("Loaded Inventory data")

    def configure_raster_data(self):
        """
        Clips the raster data according to the boundry data of the chosen district
        :return: None
        """
        dem_path = config.DEM_DIR / "P5_PAN_CD_N30_000_E078_000_DEM_30m.tif"
        lithology_path = config.GEOLOGY_DIR / "Lithology.shp"
        fault_path = config.GEOLOGY_DIR / "Fault.shp"
        vrt_path = config.PROCESSED_DATA_DIR / "lulc_mosaic.vrt"
        vrt_path.parent.mkdir(parents=True, exist_ok=True)
        lulc_path = config.RAW_DATA_DIR / "lulc"

        # Save boundary to a temporary file for gdal.Warp
        boundary_path = config.INTERIM_DATA_DIR / f"{self.district}_boundary.shp"

        print("Loading DEM data")
        # Reproject and clip DEM using gdal.Warp
        clipped_dem_path = config.INTERIM_DATA_DIR / "clipped_dem.tif"
        gdal.Warp(
            str(clipped_dem_path),
            str(dem_path),
            cutlineDSName=str(boundary_path),
            cropToCutline=True,
            dstSRS=config.TARGET_CRS
        )

        print("Loading Lithology")
        #Clip lithology
        lithology_gdf = gpd.read_file(lithology_path).to_crs(config.TARGET_CRS)
        clipped_lithology = gpd.overlay(lithology_gdf, self.district_boundary, how='intersection')
        clipped_lithology.to_file(config.INTERIM_DATA_DIR / "clipped_lithology.shp")

        print("Loading Faultline")
        #Clip Faultline
        fault_gdf = gpd.read_file(fault_path).to_crs(config.TARGET_CRS)
        clipped_fault = gpd.overlay(fault_gdf, self.district_boundary, how='intersection')
        clipped_fault.to_file(config.INTERIM_DATA_DIR / "clipped_fault.shp")

        print("Loading Lulc")
        #Clip Lulc
        lulc_files = list(lulc_path.glob("*.tif"))
        vrt_options = gdal.BuildVRTOptions(resampleAlg='nearest')
        gdal.BuildVRT(str(vrt_path), [str(f) for f in lulc_files], options=vrt_options)

        clipped_lulc_path = config.INTERIM_DATA_DIR / "clipped_lulc.tif"
        gdal.Warp(
            str(clipped_lulc_path),
            str(vrt_path),
            cutlineDSName=str(boundary_path),
            cropToCutline=True,
            dstSRS=config.TARGET_CRS
        )

    def calculate_topographic_factors(self):
        """
        Calculating Slope, Apect, Curvature from DEM using GDAL
        :return:
        """
        print("Deriving Topographic Features...")




if __name__ == "__main__":
    Preprocessing("Chamoli")