/**
 * @file soil_topography_v3.0_static.js
 * @purpose Extract static woreda-level topography (Copernicus DEM GLO-30) and cropland-weighted soil properties
 *          (SoilGrids 250 m v2.0) for Oromia Region across 8 area-balanced partitions.
 * @source_dataset COPERNICUS/DEM/GLO30 (30 m), projects/soilgrids-isric/*_mean (250 m),
 *                 ESA/WorldCover/v200 (10 m, class 40 cropland weight).
 * @date_range Static (time-invariant; ESA WorldCover v200 reflects 2021 land cover).
 * @study_boundary projects/ethiopia-crop-yield-research/assets/eth_admin3 filtered to adm1_name == 'Oromia' (349 woredas).
 * @exported_fields Topography: adm3_pcode, adm3_name, adm2_name, adm2_pcode, adm1_name, adm1_pcode, area_km2,
 *                  cropland_fraction, elevation_mean, elevation_stdDev, slope_mean, slope_stdDev, aspect_mean,
 *                  northness_mean, eastness_mean, elevation_crop_mean, slope_crop_mean, aspect_crop_mean,
 *                  northness_crop_mean, eastness_crop_mean, elev_lt1500_crop_share, elev_1500_2300_crop_share,
 *                  elev_gte2300_crop_share, topo_scale_m, script_version.
 *                  Soil: ID fields, area_km2, soc/phh2o/clay/sand/silt/nitrogen/cec/bdod across 0-5, 5-15, 15-30,
 *                  30-60 cm, soil_valid_fraction, soil_scale_m, script_version.
 * @scale_and_units DEM at 30 m (m, deg); SoilGrids at 250 m divided by official catalog factors (10 or 100).
 *                  Note: SoilGrids nitrogen_mean asset is 10x higher than documented; downstream pipeline applies /10.
 * @aggregation_procedure Single-pass ee.Reducer.sum() over value, value^2, and cropland weights (w),
 *                        computing population SD as sqrt(E[x^2] - E[x]^2) and circular mean aspect from sin/cos.
 * @expected_outputs topo_woreda_part{1..8}of8.csv and soil_woreda_part{1..8}of8.csv.
 */

// OROMIA SOIL + TOPOGRAPHY, v3: one-pass, partitioned, independent exports
// MODE: 'TEST'       5 woredas, 1 part (compare against the old TEST csv)
//       'PILOT'      one partition only (measure, then multiply by N_PARTS)
//       'PRODUCTION' all partitions, or PARTS_TO_RUN
var MODE = 'PRODUCTION';
var N_PARTS = 8;
var PILOT_PART = 0;        // 0-based
var PARTS_TO_RUN = null;   // e.g. [2, 5] to rerun failed parts
var RUN_TOPO = true, RUN_SOIL = true;

var ASSET = 'projects/ethiopia-crop-yield-research/assets/eth_admin3';
var REGION_FIELD = 'adm1_name', REGION_VALUE = 'Oromia';
var CODE_FIELD = 'adm3_pcode', NAME_FIELD = 'adm3_name';
var ID_FIELDS = [CODE_FIELD, NAME_FIELD, 'adm2_name', 'adm2_pcode', REGION_FIELD, 'adm1_pcode'];
var TOPO_SCALE = 30, SOIL_SCALE = 250;
var CROP_CLASS = 40, ELEV_LOW = 1500, ELEV_HIGH = 2300;
var TOPO_TILESCALE = 8;    // raise to 16 only if you get "memory limit" errors
var SOIL_TILESCALE = 4;
var SCRIPT_VERSION = 'v3.0 (2026-11-29)';

// ---------- boundaries ----------
var ALL = ee.FeatureCollection(ASSET);
var available = ALL.first().propertyNames().getInfo();
[REGION_FIELD, NAME_FIELD, CODE_FIELD].forEach(function (f) {
  if (available.indexOf(f) === -1) throw new Error('Missing column: ' + f);
});
ID_FIELDS = ID_FIELDS.filter(function (f) { return available.indexOf(f) !== -1; });

var UNITS = ALL.filter(ee.Filter.eq(REGION_FIELD, REGION_VALUE));
if (MODE === 'TEST') UNITS = UNITS.sort(CODE_FIELD).limit(5);
var nUnits = UNITS.size().getInfo();
if (nUnits === 0) throw new Error('No woredas matched ' + REGION_VALUE);
if (UNITS.aggregate_array(CODE_FIELD).distinct().size().getInfo() !== nUnits)
  throw new Error('Duplicate woreda codes. Inspect the boundary file.');
print('Woredas:', nUnits);

var WITH_AREA = UNITS.map(function (f) {
  return f.set('area_km2', f.geometry().area(100).divide(1e6));
});

// ---------- greedy, area-balanced, deterministic partitions ----------
var nParts = (MODE === 'TEST') ? 1 : N_PARTS;
var rows = WITH_AREA.reduceColumns({
  reducer: ee.Reducer.toList(2), selectors: [CODE_FIELD, 'area_km2']
}).get('list').getInfo();
rows.sort(function (a, b) { return (b[1] - a[1]) || (a[0] < b[0] ? -1 : 1); });

var bins = [];
for (var i = 0; i < nParts; i++) bins.push({ids: [], area: 0});
rows.forEach(function (r) {
  var k = 0;
  for (var j = 1; j < nParts; j++) if (bins[j].area < bins[k].area) k = j;
  bins[k].ids.push(r[0]); bins[k].area += r[1];
});
var totalArea = bins.reduce(function (s, b) { return s + b.area; }, 0);
print('Partition area km2:', bins.map(function (b) { return Math.round(b.area); }));
print('Woredas per partition:', bins.map(function (b) { return b.ids.length; }));

var partsToRun = (MODE === 'PILOT') ? [PILOT_PART]
  : (MODE === 'TEST') ? [0]
  : (PARTS_TO_RUN || bins.map(function (_, i) { return i; }));
if (MODE === 'PILOT') {
  print('Pilot covers ' + (100 * bins[PILOT_PART].area / totalArea).toFixed(1) +
        '% of area. Full cost is roughly pilot EECU x ' + N_PARTS);
}
var SUFFIX = (MODE === 'TEST') ? '_TEST' : (MODE === 'PILOT') ? '_PILOT' : '';

// ---------- shared helpers ----------
// put value on feature only if den > 0, otherwise leave the cell empty (never zero)
function put(f, name, den, value) {
  return ee.Feature(ee.Algorithms.If(den.gt(0), f.set(name, value), f));
}
function deg(east, north) {
  return east.atan2(north).multiply(180 / Math.PI).add(360).mod(360);
}

// ---------- cropland weight (ESA WorldCover class 40 -> fraction per pixel) ----------
var cropland = ee.ImageCollection('ESA/WorldCover/v200').first().select('Map').eq(CROP_CLASS);
function cropFractionOn(proj) {
  return cropland.reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096})
    .reproject(proj).unmask(0).rename('w');
}

// ---------- topography: ONE reduceRegions pass ----------
var demTiles = ee.ImageCollection('COPERNICUS/DEM/GLO30').select('DEM');
var demProj = demTiles.first().projection();
var dem = demTiles.mosaic().setDefaultProjection(demProj);
var slope = ee.Terrain.slope(dem);
var aRad = ee.Terrain.aspect(dem).updateMask(slope.gt(0)).multiply(Math.PI / 180);
var north = aRad.cos(), east = aRad.sin();

var w30 = cropFractionOn(demProj.atScale(TOPO_SCALE));
var wA = w30.updateMask(dem.mask()).rename('wA');     // weight where elevation/slope valid
var wB = w30.updateMask(aRad.mask()).rename('wB');    // weight where aspect valid (flat excluded)
var cntA = ee.Image(1).updateMask(dem.mask()).rename('cntA');
var cntB = ee.Image(1).updateMask(aRad.mask()).rename('cntB');

var topoSums = ee.Image.cat([
  // whole woreda: sums of x, x^2 and pixel counts
  dem.rename('e'), dem.pow(2).rename('e2'),
  slope.rename('s'), slope.pow(2).rename('s2'),
  north.rename('n'), east.rename('ea'), cntA, cntB,
  // cropland-weighted: sums of x*w, plus the weight sums
  dem.multiply(w30).rename('c_e'), slope.multiply(w30).rename('c_s'),
  north.multiply(w30).rename('c_n'), east.multiply(w30).rename('c_ea'),
  dem.lt(ELEV_LOW).multiply(w30).rename('c_lo'),
  dem.gte(ELEV_LOW).and(dem.lt(ELEV_HIGH)).multiply(w30).rename('c_mid'),
  dem.gte(ELEV_HIGH).multiply(w30).rename('c_hi'),
  wA, wB
]);

var COL_LO = 'elev_lt' + ELEV_LOW + '_crop_share';
var COL_MID = 'elev_' + ELEV_LOW + '_' + ELEV_HIGH + '_crop_share';
var COL_HI = 'elev_gte' + ELEV_HIGH + '_crop_share';

function finishTopo(f) {
  var d = f.toDictionary();
  function g(k) { return ee.Number(d.get(k, 0)); }
  var nA = g('cntA'), nB = g('cntB'), a = g('wA'), b = g('wB');
  function sd(sum, sq) {
    return g(sq).divide(nA).subtract(g(sum).divide(nA).pow(2)).max(0).sqrt();
  }
  f = put(f, 'cropland_fraction', nA, a.divide(nA));
  f = put(f, 'elevation_mean', nA, g('e').divide(nA));
  f = put(f, 'elevation_stdDev', nA, sd('e', 'e2'));
  f = put(f, 'slope_mean', nA, g('s').divide(nA));
  f = put(f, 'slope_stdDev', nA, sd('s', 's2'));
  f = put(f, 'northness_mean', nB, g('n').divide(nB));
  f = put(f, 'eastness_mean', nB, g('ea').divide(nB));
  f = put(f, 'aspect_mean', nB, deg(g('ea'), g('n')));
  f = put(f, 'elevation_crop_mean', a, g('c_e').divide(a));
  f = put(f, 'slope_crop_mean', a, g('c_s').divide(a));
  f = put(f, 'northness_crop_mean', b, g('c_n').divide(b));
  f = put(f, 'eastness_crop_mean', b, g('c_ea').divide(b));
  f = put(f, 'aspect_crop_mean', b, deg(g('c_ea'), g('c_n')));
  f = put(f, COL_LO, a, g('c_lo').divide(a));
  f = put(f, COL_MID, a, g('c_mid').divide(a));
  f = put(f, COL_HI, a, g('c_hi').divide(a));
  return f.set({topo_scale_m: TOPO_SCALE, script_version: SCRIPT_VERSION});
}
var TOPO_OUT = ID_FIELDS.concat(['area_km2', 'cropland_fraction',
  'elevation_mean', 'elevation_stdDev', 'slope_mean', 'slope_stdDev',
  'aspect_mean', 'northness_mean', 'eastness_mean',
  'elevation_crop_mean', 'slope_crop_mean', 'aspect_crop_mean',
  'northness_crop_mean', 'eastness_crop_mean', COL_LO, COL_MID, COL_HI,
  'topo_scale_m', 'script_version']);

// ---------- soil: ONE pass, shared denominator ----------
var DEPTHS = ['0-5cm', '5-15cm', '15-30cm', '30-60cm'];
var SOIL = [
  {key: 'soc', factor: 10, suffix: 'gkg'}, {key: 'phh2o', factor: 10, suffix: 'ph'},
  {key: 'clay', factor: 10, suffix: 'pct'}, {key: 'sand', factor: 10, suffix: 'pct'},
  {key: 'silt', factor: 10, suffix: 'pct'}, {key: 'nitrogen', factor: 100, suffix: 'gkg'},
  {key: 'cec', factor: 10, suffix: 'cmolckg'}, {key: 'bdod', factor: 100, suffix: 'kgdm3'}
];
function soilCol(p, d) { return p.key + '_' + d.replace('-', '_') + '_' + p.suffix; }
var soil = ee.Image.cat(SOIL.map(function (p) {
  var oldN = DEPTHS.map(function (d) { return p.key + '_' + d + '_mean'; });
  var newN = DEPTHS.map(function (d) { return soilCol(p, d); });
  return ee.Image('projects/soilgrids-isric/' + p.key + '_mean')
    .select(oldN).divide(p.factor).rename(newN);
}));
var soilBands = soil.bandNames().getInfo();

var w250 = cropFractionOn(soil.select(0).projection());
var soilMask = soil.select(0).mask();     // ASSUMPTION: all SoilGrids bands share this mask
var soilSums = soil.multiply(w250)        // keeps band names: sum(value * w)
  .addBands(w250.updateMask(soilMask).rename('den'))
  .addBands(w250.multiply(soilMask.unmask(0)).rename('validW'))
  .addBands(w250.rename('wAll'));

function finishSoil(f) {
  var d = f.toDictionary();
  var den = ee.Number(d.get('den', 0));
  var wAll = ee.Number(d.get('wAll', 0));
  soilBands.forEach(function (n) {
    f = put(f, n, den, ee.Number(d.get(n, 0)).divide(den));
  });
  f = put(f, 'soil_valid_fraction', wAll, ee.Number(d.get('validW', 0)).divide(wAll));
  return f.set({soil_scale_m: SOIL_SCALE, script_version: SCRIPT_VERSION});
}
var SOIL_OUT = ID_FIELDS.concat(['area_km2']).concat(soilBands)
  .concat(['soil_valid_fraction', 'soil_scale_m', 'script_version']);

// ---------- create the exports ----------
partsToRun.forEach(function (i) {
  var part = WITH_AREA.filter(ee.Filter.inList(CODE_FIELD, bins[i].ids));
  var label = '_part' + (i + 1) + 'of' + nParts + SUFFIX;
  print('Part ' + (i + 1) + ': ' + bins[i].ids.length + ' woredas, ' +
        Math.round(bins[i].area) + ' km2');

  if (RUN_TOPO) {
    Export.table.toDrive({
      collection: topoSums.reduceRegions({
        collection: part, reducer: ee.Reducer.sum(),
        scale: TOPO_SCALE, tileScale: TOPO_TILESCALE
      }).map(finishTopo),
      description: 'topo_woreda' + label, fileFormat: 'CSV', selectors: TOPO_OUT
    });
  }
  if (RUN_SOIL) {
    Export.table.toDrive({
      collection: soilSums.reduceRegions({
        collection: part, reducer: ee.Reducer.sum(),
        scale: SOIL_SCALE, tileScale: SOIL_TILESCALE
      }).map(finishSoil),
      description: 'soil_woreda' + label, fileFormat: 'CSV', selectors: SOIL_OUT
    });
  }
});
Map.centerObject(UNITS, 6);
