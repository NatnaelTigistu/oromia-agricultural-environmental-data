/**
 * @file landsat_v1.0_monthly_vegetation.js
 * @purpose Extract monthly cropland-masked Landsat 8/9 vegetation indices per woreda for Oromia Region (2015–2024).
 * @source_dataset LANDSAT/LC08/C02/T1_L2 merged with LANDSAT/LC09/C02/T1_L2;
 *                 cropland mask from ESA/WorldCover/v200 (class 40 >= 50% of 30 m pixel, EPSG:32637).
 * @date_range 2015-01-01 to 2024-12-31 (120 months across 4 area-balanced woreda partitions per year).
 * @study_boundary projects/ethiopia-crop-yield-research/assets/eth_admin3 filtered to adm1_name == 'Oromia' (349 woredas).
 * @exported_fields adm3_pcode, adm3_name, adm2_name, adm2_pcode, adm1_name, adm1_pcode, area_km2,
 *                  year, month, n_images_total, n_images_l9,
 *                  ndvi_mean, ndvi_median, ndvi_max_mean, evi_mean, evi_median, ndmi_mean,
 *                  valid_pixel_fraction, mean_valid_obs_per_pixel, scale_m, crop_only, script_version.
 * @scale_and_units Collection 2 Level 2 surface reflectance scaling: SR * 0.0000275 - 0.2 (valid range 0–1);
 *                  QA_PIXEL bits 0–5 == 0 and QA_RADSAT == 0; spatial scale 30 m; missing cells exported as -9999.
 * @aggregation_procedure Per-scene NDVI/EVI/NDMI masked to clear cropland pixels, reduced temporally per month
 *                        (median NDVI/EVI/NDMI, max NDVI, valid observation count), then spatially reduced per woreda
 *                        using combined mean and median reducers (tileScale=4).
 * @expected_outputs landsat_monthly_{year}_part{1..4}of4.csv (merged into landsat_monthly_woreda_2015_2024.csv).
 */

// =====================================================================
// LANDSAT 8/9 MONTHLY VEGETATION INDICES PER WOREDA, v1 (2015-2024)
// MODE: 'TEST' | 'PILOT' (one year, one part) | 'PRODUCTION'
// =====================================================================

var MODE = 'PRODUCTION';
var START_YEAR = 2015, END_YEAR = 2024;
var N_PARTS = 4;
var PILOT_YEAR = 2020, PILOT_PART = 0;
var RUNS = null;              // e.g. [[2019,2],[2022,0]] = [year, part0based] to rerun

var ASSET = 'projects/ethiopia-crop-yield-research/assets/eth_admin3';
var REGION_FIELD = 'adm1_name', REGION_VALUE = 'Oromia';   // null = all units
var CODE_FIELD = 'adm3_pcode', NAME_FIELD = 'adm3_name';
var ID_FIELDS = [CODE_FIELD, NAME_FIELD, 'adm2_name', 'adm2_pcode', 'adm1_name', 'adm1_pcode'];

var SCALE = 30, TILESCALE = 4;
var CROP_ONLY = true;         // true = statistics over cropland pixels only (WorldCover class 40,
                              // >= 50% of the 30 m pixel); false = whole woreda
var CROP_CLASS = 40, CROP_MIN_FRAC = 0.5;
var SCRIPT_VERSION = 'landsat v1.0 (2026-11-30)';

// ---------- boundaries ----------
var ALL = ee.FeatureCollection(ASSET);
var available = ALL.first().propertyNames().getInfo();
ID_FIELDS = ID_FIELDS.filter(function (f) { return available.indexOf(f) !== -1; });
var UNITS = ALL;
if (REGION_VALUE !== null) UNITS = UNITS.filter(ee.Filter.eq(REGION_FIELD, REGION_VALUE));
if (MODE === 'TEST') UNITS = UNITS.sort(CODE_FIELD).limit(5);
var nUnits = UNITS.size().getInfo();
if (nUnits === 0) throw new Error('No units matched.');
if (UNITS.aggregate_array(CODE_FIELD).distinct().size().getInfo() !== nUnits)
  throw new Error('Duplicate unit codes.');
print('Units:', nUnits);

// ---------- area-balanced deterministic partitions ----------
var nParts = (MODE === 'TEST') ? 1 : N_PARTS;
var WITH_AREA = UNITS.map(function (f) {
  return f.set('area_km2', f.geometry().area(100).divide(1e6));
});

var rows = WITH_AREA.reduceColumns({
  reducer: ee.Reducer.toList(2),
  selectors: [CODE_FIELD, 'area_km2']
}).get('list').getInfo();

rows.sort(function (a, b) { return (b[1] - a[1]) || (a[0] < b[0] ? -1 : 1); });

var bins = [];
for (var i = 0; i < nParts; i++) bins.push({ids: [], area: 0});

rows.forEach(function (r) {
  var k = 0;
  for (var j = 1; j < nParts; j++)
    if (bins[j].area < bins[k].area) k = j;
  bins[k].ids.push(r[0]);
  bins[k].area += r[1];
});

print('Woredas per part:', bins.map(function (b) { return b.ids.length; }));

var runs = [];
if (MODE === 'TEST') runs = [[2019, 0]];
else if (MODE === 'PILOT') runs = [[PILOT_YEAR, PILOT_PART]];
else if (RUNS) runs = RUNS;
else for (var y = START_YEAR; y <= END_YEAR; y++)
  for (var p = 0; p < nParts; p++) runs.push([y, p]);

var SUFFIX = (MODE === 'TEST') ? '_TEST' : (MODE === 'PILOT') ? '_PILOT' : '';

// ---------- Landsat 8 + 9 Collection 2 Level 2 ----------
var LS = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
  .merge(ee.ImageCollection('LANDSAT/LC09/C02/T1_L2'));

// cloud mask: QA_PIXEL bits 0-5 must be 0 (fill, dilated cloud, cirrus, cloud, shadow, snow),
// no radiometric saturation, and scaled reflectance inside 0-1
function maskAndIndex(img) {
  var sr = img.select(
    ['SR_B2', 'SR_B4', 'SR_B5', 'SR_B6'],
    ['blue', 'red', 'nir', 'swir1']
  ).multiply(0.0000275).add(-0.2);  // official C2 L2 scaling

  var qaOk = img.select('QA_PIXEL').bitwiseAnd(63).eq(0);
  var radOk = img.select('QA_RADSAT').eq(0);
  var rngOk = sr.gte(0).and(sr.lte(1)).reduce(ee.Reducer.min());

  sr = sr.updateMask(qaOk.and(radOk).and(rngOk));

  var blue = sr.select('blue');
  var red = sr.select('red');
  var nir = sr.select('nir');
  var sw = sr.select('swir1');

  var ndvi = nir.subtract(red).divide(nir.add(red)).rename('ndvi');

  var evi = nir.subtract(red).multiply(2.5)
    .divide(nir.add(red.multiply(6)).subtract(blue.multiply(7.5)).add(1))
    .rename('evi');

  var ndmi = nir.subtract(sw).divide(nir.add(sw)).rename('ndmi');

  return ee.Image.cat([ndvi, evi, ndmi]);
}

var cropMask = ee.ImageCollection('ESA/WorldCover/v200').first()
  .select('Map').eq(CROP_CLASS)
  .reduceResolution({
    reducer: ee.Reducer.mean(),
    maxPixels: 64
  })
  .reproject({crs: 'EPSG:32637', scale: SCALE})
  .gte(CROP_MIN_FRAC);

function monthStats(col) {
  var vi = col.map(maskAndIndex);

  var med = vi.median().rename(['ndvi_med', 'evi_med', 'ndmi_med']);
  var pixMax = vi.select('ndvi').max().rename('ndvi_pixmax');
  var cnt = vi.select('ndvi').count().rename('obs_count');
  var valid = med.select('ndvi_med').mask().unmask(0).rename('valid');

  var img = ee.Image.cat([med, pixMax, cnt, valid]);

  return CROP_ONLY ? img.updateMask(cropMask) : img;
}

var OUT = ID_FIELDS.concat([
  'area_km2', 'year', 'month', 'n_images_total', 'n_images_l9',
  'ndvi_mean', 'ndvi_median', 'ndvi_max_mean', 'evi_mean', 'evi_median', 'ndmi_mean',
  'valid_pixel_fraction', 'mean_valid_obs_per_pixel',
  'scale_m', 'crop_only', 'script_version'
]);

var stat = ee.Reducer.mean().combine({
  reducer2: ee.Reducer.median(),
  sharedInputs: true
});

function monthFC(part, y, m) {
  var start = ee.Date.fromYMD(y, m, 1);
  var end = start.advance(1, 'month');

  var col = LS.filterBounds(part.geometry()).filterDate(start, end);
  var l9 = col.filter(ee.Filter.eq('SPACECRAFT_ID', 'LANDSAT_9')).size();

  // CHANGED: Store reducer output before mapping.
  var reduced = monthStats(col).reduceRegions({
    collection: part,
    reducer: stat,
    scale: SCALE,
    tileScale: TILESCALE
  });

  // CHANGED: Inspect actual reducer output property names.
  print('Reducer output properties:', reduced.first().propertyNames());

  return reduced.map(function (f) {
    var d = f.toDictionary();
    var g = function (k) {
      return d.get({
        key: k,
        defaultValue: -9999
      });
};

    return f.set({
      year: y,
      month: m,
      n_images_total: col.size(),
      n_images_l9: l9,

      ndvi_mean: g('ndvi_med_mean'),
      ndvi_median: g('ndvi_med_median'),
      ndvi_max_mean: g('ndvi_pixmax_mean'),

      evi_mean: g('evi_med_mean'),
      evi_median: g('evi_med_median'),
      ndmi_mean: g('ndmi_med_mean'),

      valid_pixel_fraction: g('valid_mean'),
      mean_valid_obs_per_pixel: g('obs_count_mean'),

      scale_m: SCALE,
      crop_only: CROP_ONLY,
      script_version: SCRIPT_VERSION
    });
  });
}

// ---------- one export per (year, part) ----------
runs.forEach(function (r) {
  var y = r[0], p = r[1];

  var part = WITH_AREA.filter(
    ee.Filter.inList(CODE_FIELD, bins[p].ids)
  );

  var months = (MODE === 'TEST')
    ? [6, 7]
    : [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];

  var fc = ee.FeatureCollection(
    months.map(function (m) {
      return monthFC(part, y, m);
    })
  ).flatten();

  Export.table.toDrive({
    collection: fc,
    description: 'landsat_monthly_' + y + '_part' + (p + 1) + 'of' + nParts + SUFFIX,
    fileFormat: 'CSV',
    selectors: OUT
  });
});

Map.centerObject(UNITS, 6);
