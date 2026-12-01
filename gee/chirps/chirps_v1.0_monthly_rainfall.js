/**
 * @file chirps_v1.0_monthly_rainfall.js
 * @purpose Extract monthly woreda-level rainfall and dry/wet spell indicators for Oromia Region (2015–2024).
 * @source_dataset UCSB-CHG/CHIRPS/DAILY (band: precipitation, mm/day).
 * @date_range 2015-01-01 to 2024-12-31 (120 months; TEST mode runs 2015 months 1–2 on 5 woredas).
 * @study_boundary projects/ethiopia-crop-yield-research/assets/eth_admin3 filtered to adm1_name == 'Oromia' (349 woredas).
 * @exported_fields adm3_pcode, adm3_name, adm2_name, adm2_pcode, adm1_name, adm1_pcode,
 *                  year, month, n_days_in_month, total_mm, mean_mm_day, rainy_days,
 *                  max_daily_mm, sd_daily_mm, max5day_mm, max_dry_spell_days,
 *                  rain_thresh_mm, window_days, chirps_scale_m, script_version.
 * @scale_and_units Native CHIRPS daily precipitation in mm/day; spatial reduction at 5566 m (~0.05 deg).
 * @aggregation_procedure Daily images aggregated per month (sum, mean, count >= 1 mm/day, max, population stdDev,
 *                        rolling 5-day max ending in month, max consecutive dry days < 1 mm/day within month),
 *                        then spatially averaged per woreda via ee.Reducer.mean() (tileScale=2).
 * @expected_outputs chirps_monthly_2015.csv .. chirps_monthly_2024.csv (merged into chirps_monthly_woreda_2015_2024.csv).
 * @note Original script provided with MODE = 'TEST'; production exports were run with MODE = 'PRODUCTION'.
 */

// CHIRPS MONTHLY RAINFALL INDICATORS PER WOREDA, v1
// MODE: 'TEST'       2015 only, 5 woredas (check correctness)
//       'PILOT'      PILOT_YEAR only, all woredas (measure cost, x10 for total)
//       'PRODUCTION' all years, or YEARS_TO_RUN
var MODE = 'TEST';
var START_YEAR = 2015, END_YEAR = 2024;
var PILOT_YEAR = 2015;
var YEARS_TO_RUN = null;     // e.g. [2019, 2022] to rerun failed years

var ASSET = 'projects/ethiopia-crop-yield-research/assets/eth_admin3';
var REGION_FIELD = 'adm1_name', REGION_VALUE = 'Oromia';   // REGION_VALUE = null -> all units
var CODE_FIELD = 'adm3_pcode', NAME_FIELD = 'adm3_name';
var ID_FIELDS = [CODE_FIELD, NAME_FIELD, 'adm2_name', 'adm2_pcode', 'adm1_name', 'adm1_pcode'];

var RAIN_THRESH = 1;     // mm/day: rainy day if >= this; dry day if < this
var WINDOW_DAYS = 5;     // window for maximum accumulated rainfall
var SCALE = 5566;        // CHIRPS native resolution (m)
var TILESCALE = 2;
var SCRIPT_VERSION = 'chirps v1.0 (2026-11-30)';

// ---------- boundaries ----------
var ALL = ee.FeatureCollection(ASSET);
var available = ALL.first().propertyNames().getInfo();
[CODE_FIELD, NAME_FIELD].forEach(function (f) {
  if (available.indexOf(f) === -1) throw new Error('Missing column: ' + f);
});
ID_FIELDS = ID_FIELDS.filter(function (f) { return available.indexOf(f) !== -1; });

var UNITS = ALL;
if (REGION_VALUE !== null) UNITS = UNITS.filter(ee.Filter.eq(REGION_FIELD, REGION_VALUE));
if (MODE === 'TEST') UNITS = UNITS.sort(CODE_FIELD).limit(5);
var nUnits = UNITS.size().getInfo();
if (nUnits === 0) throw new Error('No units matched.');
if (UNITS.aggregate_array(CODE_FIELD).distinct().size().getInfo() !== nUnits)
  throw new Error('Duplicate unit codes. Inspect the boundary file.');
print('Units:', nUnits, '| expected rows per year:', nUnits * 12);

var years = (MODE === 'TEST') ? [START_YEAR]
  : (MODE === 'PILOT') ? [PILOT_YEAR]
  : (YEARS_TO_RUN || ee.List.sequence(START_YEAR, END_YEAR).getInfo());
var SUFFIX = (MODE === 'TEST') ? '_TEST' : (MODE === 'PILOT') ? '_PILOT' : '';

// ---------- CHIRPS ----------
var CHIRPS = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').select('precipitation');

// longest run of consecutive dry days inside the month (spell is cut at month boundaries)
function dryStep(img, prev) {
  prev = ee.Image(prev);
  var dry = ee.Image(img).lt(RAIN_THRESH);
  var run = prev.select('run').add(1).multiply(dry).rename('run');
  var mx = prev.select('maxrun').max(run).rename('maxrun');
  return run.addBands(mx);
}
var DRY_INIT = ee.Image.cat([ee.Image(0).rename('run'), ee.Image(0).rename('maxrun')]);

function monthImage(y, m) {
  var start = ee.Date.fromYMD(y, m, 1);
  var end = start.advance(1, 'month');
  var col = CHIRPS.filterDate(start, end).sort('system:time_start');
  var nDays = end.difference(start, 'day').round();

  var total = col.sum().rename('total_mm');
  var mean = col.mean().rename('mean_mm_day');
  var rainy = col.map(function (i) { return i.gte(RAIN_THRESH); }).sum().rename('rainy_days');
  var mx = col.max().rename('max_daily_mm');
  var sd = col.reduce(ee.Reducer.stdDev()).rename('sd_daily_mm');   // population SD

  var dryRun = ee.Image(col.iterate(dryStep, DRY_INIT)).select('maxrun').rename('max_dry_spell_days');

  // max N-day accumulation: windows ENDING on each day of the month (may start in prior month)
  var ext = CHIRPS.filterDate(start.advance(-(WINDOW_DAYS - 1), 'day'), end)
    .sort('system:time_start');
  var list = ext.toList(nDays.add(WINDOW_DAYS - 1));
  var sums = ee.List.sequence(0, nDays.subtract(1)).map(function (i) {
    i = ee.Number(i);
    return ee.ImageCollection(list.slice(i, i.add(WINDOW_DAYS))).sum();
  });
  var max5 = ee.ImageCollection.fromImages(sums).max().rename('max' + WINDOW_DAYS + 'day_mm');

  return ee.Image.cat([total, mean, rainy, mx, sd, max5, dryRun]);
}

var METRICS = ['total_mm', 'mean_mm_day', 'rainy_days', 'max_daily_mm', 'sd_daily_mm',
               'max' + WINDOW_DAYS + 'day_mm', 'max_dry_spell_days'];
var OUT = ID_FIELDS.concat(['year', 'month', 'n_days_in_month']).concat(METRICS)
  .concat(['rain_thresh_mm', 'window_days', 'chirps_scale_m', 'script_version']);

function monthFC(y, m) {
  var nd = new Date(y, m, 0).getDate();
  return monthImage(y, m).reduceRegions({
    collection: UNITS, reducer: ee.Reducer.mean(), scale: SCALE, tileScale: TILESCALE
  }).map(function (f) {
    return f.set({
      year: y, month: m, n_days_in_month: nd,
      rain_thresh_mm: RAIN_THRESH, window_days: WINDOW_DAYS,
      chirps_scale_m: SCALE, script_version: SCRIPT_VERSION
    });
  });
}

// ---------- one export per year ----------
years.forEach(function (y) {
  var months = (MODE === 'TEST') ? [1, 2] : [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
  var fcs = months.map(function (m) { return monthFC(y, m); });
  Export.table.toDrive({
    collection: ee.FeatureCollection(fcs).flatten(),
    description: 'chirps_monthly_' + y + SUFFIX,
    fileFormat: 'CSV', selectors: OUT
  });
});
Map.centerObject(UNITS, 6);
