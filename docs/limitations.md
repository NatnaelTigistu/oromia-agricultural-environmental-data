# Limitations & Caveats

1. **No Agricultural Yield Target Yet:** CSA / ESS crop-yield observations for maize, wheat, and teff are not yet included. Environmental datasets alone cannot train or validate yield models.
2. **Boundary Version vs. Historical CSA Records:** Boundaries reflect HDX/OCHA COD-AB v04 (`2025-01-01`, 349 woredas). Historical CSA records (2015–2024) may use older woreda splits/names or zone-level (`adm2`) aggregation and must be reconciled before joining.
3. **Cloud-Induced Landsat Missingness:** 3.65% of woreda-months (17.05% in July, 11.09% in August — peak *Meher* growing season) have `NaN` Landsat indices due to cloud cover. Landsat 9 only contributes from late 2021 onward.
4. **Static 2021 Cropland Mask:** ESA WorldCover v200 (2021) is applied as a static mask across 2015–2024 and does not distinguish maize, wheat, teff, or other crops.
5. **Spatial Scale Mismatch:** ERA5-Land (~11.1 km), CHIRPS (~5.6 km), and TerraClimate (~4.6 km) are coarser than small urban woredas (`11 woredas < 15 km²`, flagged via `small_area_flag`).
6. **Digital Surface Model (DSM):** Copernicus GLO-30 includes tree canopies and buildings, not bare-earth terrain.
7. **Low-Cropland Woredas:** 26 pastoral/agro-pastoral woredas have `cropland_fraction < 0.05` (`low_crop_flag`), making cropland-weighted averages less representative.
8. **Month-Boundary Truncation:** `chirps_max_dry_spell_days` is reset at calendar month boundaries.
9. **Missing GEE Scripts for Two Sources:** TerraClimate/ERA5-Land and iSDAsoil GEE `.js` scripts were executed externally and are not included in `gee/`.
