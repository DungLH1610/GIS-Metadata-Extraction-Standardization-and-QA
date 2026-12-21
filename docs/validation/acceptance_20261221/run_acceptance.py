from pathlib import Path
import csv, hashlib, json, os, shutil, subprocess, sys
import numpy as np
from osgeo import gdal, ogr
gdal.UseExceptions()
ogr.UseExceptions()
repo, run = map(Path, sys.argv[1:])
root = repo.parent
v1 = root/'ha_tu_gis_pilot_v1'/'data'
v2 = root/'gis_mo_than_viet_nam_v2'/'data'
data=repo/'data'
ec=data/'03_error_cases'
out=run/'results'; out.mkdir()
inp=run/'inputs'; inp.mkdir()
snap=run/'snapshot'; snap.mkdir()
exts={'.gpkg','.shp','.geojson','.tif','.tiff'}
keys=('xmin','ymin','xmax','ymax')
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def git(*a): return subprocess.check_output([os.environ['HATU_GIT_EXE'],'-C',str(repo),*a], text=True).strip()
head=git('rev-parse','HEAD')
assert not git('status','--porcelain','--','src','schemas'), 'Application sources changed before snapshot'
def put(p,d,name=None):
    d.mkdir(parents=True,exist_ok=True)
    t=d/(name or p.name)
    assert not t.exists()
    shutil.copy2(p,t)
    assert sha(p)==sha(t)
    sources[str(p)]=sha(p)
    if name is None:
        for s in p.parent.glob(p.stem+'.*'):
            if s!=p and s.is_file() and s.suffix.lower() not in exts:
                dest=d/s.name
                if not dest.exists(): shutil.copy2(s,dest)
                assert sha(s)==sha(dest)
                sources[str(s)]=sha(s)
    return t
sources={}
for name in git('ls-files','src','schemas').splitlines():
    p=repo/name; t=snap/name; t.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,t)
    assert sha(p)==sha(t)
assert head==git('rev-parse','HEAD') and not git('status','--porcelain','--','src','schemas')
apphash={p.relative_to(snap).as_posix():sha(p) for p in sorted(snap.rglob('*')) if p.is_file()}
def inv(d):
    return {p.relative_to(d).as_posix():sha(p) for p in sorted(d.rglob('*')) if p.is_file()}
def whole(a,b):
    for p in sorted(a.rglob('*')):
        if p.is_file():
            t=b/p.relative_to(a); t.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,t)
            assert sha(t)==sha(p); sources[str(p)]=sha(p)
def jwrite(path,obj): path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
def invoke(case):
    d=inp/case; results={}
    cmd=[sys.executable,'-B','-X','utf8','-m','src','--input',str(d),'--output',str(out/f'{case}.json'),'--html',str(out/f'{case}.html')]
    before=inv(d); jwrite(out/f'{case}.before.json',before)
    p=subprocess.run(cmd,cwd=snap,capture_output=True,env={**os.environ,'GDAL_PAM_ENABLED':'NO','PYTHONUTF8':'1'},timeout=180)
    after=inv(d); jwrite(out/f'{case}.after.json',after)
    (out/f'{case}.log').write_bytes(p.stdout+b'\n--- STDERR ---\n'+p.stderr)
    results.update(exit=p.returncode, unchanged=before==after, command=cmd)
    jf=out/f'{case}.json'; hf=out/f'{case}.html'
    results['html_exists']=hf.is_file() and hf.stat().st_size>0
    records={}; payload={}
    if jf.exists():
        payload=json.loads(jf.read_text(encoding='utf-8'),parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))
        for r in payload['datasets']:
            i=r['identification']; k=(Path(i['file_path']).relative_to(d).as_posix(),i['layer_name'])
            if k in records: raise ValueError(('duplicate_record',k))
            records[k]=r
    results['summary']=payload.get('batch_summary',{})
    report[case]=results
    return records,results
def rule(r): return sorted((c['rule_id'],c['status']) for c in r['quality']['checks'])
def ext(r): return [r['extent'][k] for k in keys]
def layer(r): return [r['statistics']['feature_count'],r['spatial_reference']['epsg_code'],ext(r)]
def rr(r):
    s=r['statistics']; return [s[k] for k in ('raster_width','raster_height','band_count','nodata_value','min_value','max_value')]
def checks(case, values):
    r=report[case]
    r['checks']=[{'field':k,'actual':actual,'expected':expected,'pass':actual==expected} for k,actual,expected in values]
    r['pass']=r['exit']==0 and r['unchanged'] and r['html_exists'] and all(x['pass'] for x in r['checks'])
def oracle(p):
    d=gdal.Open(str(p),gdal.GA_ReadOnly); b=d.GetRasterBand(1); a=b.ReadAsArray(); n=b.GetNoDataValue()
    mask=np.isnan(a)|(a==n if n is not None else False); v=a[~mask]
    return [d.RasterXSize,d.RasterYSize,d.RasterCount,n,round(float(v.min()),4),round(float(v.max()),4)],int(mask.sum()),int((v==0).sum())
def ref_all(p):
    a={}
    if p.suffix.lower() in {'.tif','.tiff'}:
        d=gdal.Open(str(p),gdal.GA_ReadOnly); s=d.GetSpatialRef(); g=d.GetGeoTransform(); w,h=d.RasterXSize,d.RasterYSize
        corners=[(g[0]+x*g[1]+y*g[2],g[3]+x*g[4]+y*g[5]) for x,y in [(0,0),(w,0),(0,h),(w,h)]]
        xs,ys=zip(*corners)
        return {None:{'raster':oracle(p)[0],'crs':crs(s),'extent':[round(c,4) for c in [min(xs),min(ys),max(xs),max(ys)]],'pixel_resolution':[round(float(np.hypot(g[1],g[4])),4),round(float(np.hypot(g[2],g[5])),4)]}}
    d=ogr.Open(str(p),0)
    for l in d:
        n=l.GetFeatureCount()
        ex=l.GetExtent() if n else None
        a[l.GetName()]={'layer':[n,crs(l.GetSpatialRef()),[ex[0],ex[2],ex[1],ex[3]] if ex else [None]*4]}
    return a
def crs(s): return f'{s.GetAuthorityName(None)}:{s.GetAuthorityCode(None)}' if s and s.GetAuthorityCode(None) else None
def compare_suite(case,original,rel=False):
    rs,z=invoke(case); expected={}
    for p in original:
        relname=p.name if not rel else p.relative_to(rel).as_posix()
        for ln,vals in ref_all(p).items():
            expected[(relname,ln)]=vals
    val=[('layer_and_file_inventory',sorted(str(k) for k in rs),sorted(str(k) for k in expected))]
    val.append(('error_records',z['summary'].get('error_records'),0))
    for k,e in expected.items():
        if k not in rs: continue
        r=rs[k]; label='/'.join(str(x) for x in k)
        if 'layer' in e:
            val.append((label+'/layer_metadata',layer(r),e['layer']))
        else:
            val.extend([(label+'/band1',rr(r),e['raster']),(label+'/CRS',r['spatial_reference']['epsg_code'],e['crs']),(label+'/extent',ext(r),e['extent']),(label+'/pixel_resolution',r['statistics']['pixel_resolution'],e['pixel_resolution'])])
    checks(case,val)
    return rs
report={}
samp=v1/'01_synthetic'/'valid'/'sample_layers.gpkg'
partial=ec/'raster_errors'/'r_partial_nodata.tif'
clean=ec/'raster_errors'/'r_clean_dem.tif'
corrupt=ec/'system_errors'/'s_corrupt_raster.tif'
put(samp,inp/'TC01')
rs,z=invoke('TC01')
checks('TC01',[('counts',[z['summary'].get(k) for k in ('total_files_scanned','total_records','error_records')],[1,2,0]),('layer_metadata',{k[1]:layer(r) for k,r in rs.items()},{'test_points':[2,'EPSG:3405',[722100,2324100,722200,2324100]],'test_lines':[1,'EPSG:3405',[722100,2324100,722300,2324300]]})])
put(partial,inp/'TC02')
base,missing,zeros=oracle(partial)
assert (missing,zeros)==(100,0)
rs,z=invoke('TC02')
checks('TC02',[('band1',rr(next(iter(rs.values()))),base),('RULE',rule(next(iter(rs.values()))),[('RR03','INFO')])])
for p,n in [(clean,'01_clean.tif'),(corrupt,'02_corrupt.tif'),(partial,'03_partial.tif')]: put(p,inp/'TC03',n)
rs,z=invoke('TC03')
checks('TC03',[('summary',[z['summary'].get(k) for k in ('total_files_scanned','total_records','raster_records','error_records')],[3,3,2,1]),('rules_by_file',{k[0]:rule(r) for k,r in rs.items()},{'01_clean.tif':[],'02_corrupt.tif':[('B01','ERROR')],'03_partial.tif':[('RR03','INFO')]})])
p=put(partial,inp/'TC04','valid_zero.tif')
ds=gdal.Open(str(p),gdal.GA_Update); b=ds.GetRasterBand(1); ar=b.ReadAsArray(); row,col=map(int,np.argwhere((ar!=b.GetNoDataValue())&(ar!=ar.max()))[0]); b.WriteArray(np.zeros((1,1),dtype=ar.dtype),col,row); b=None; ds=None
rs,z=invoke('TC04')
expected=base.copy(); expected[-2]=0.0
checks('TC04',[('band1',rr(next(iter(rs.values()))),expected),('RULE',rule(next(iter(rs.values()))),[('RR03','INFO')])])
report['TC04']['derived_pixel']={'row':row,'col':col,'value':0}
real=data/'02_realistic_openpit'/'OpenPit_Realistic_v1'
whole(real,inp/'TC05')
compare_suite('TC05',[p for p in real.rglob('*') if p.suffix.lower() in exts],real)
whole(ec,inp/'TC06')
rs,z=invoke('TC06')
with (data/'04_expected_results'/'expected_qa_findings.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
unsupported={Path(x).relative_to(inp/'TC06').as_posix() for x in z['summary'].get('unsupported_files',[])}
vals=[]
for q in rows:
    p=q['relative_path']; matching=[r for k,r in rs.items() if k[0]==p]; allrules={x for r in matching for x in rule(r)}
    actual=('UNSUPPORTED' if p in unsupported else ('MISSING' if not matching else next((s for s in ('ERROR','WARNING','UNSUPPORTED') if any(b==s for _,b in allrules)),'PASS')))
    ids=['B02'] if p in unsupported else sorted({a for a,_ in allrules})
    vals.append((q['case_id'],[actual,ids],[q['expected_status'],sorted(filter(None,q['expected_rules'].split('|')))]))
checks('TC06',vals)
hatu=list(sorted(p for p in (v1/'03_public').rglob('*') if p.suffix.lower() in exts))
whole(v1/'03_public',inp/'HATU_PUBLIC')
compare_suite('HATU_PUBLIC',hatu,v1/'03_public')
# Held outside the regression and public Ha Tu batches.
cs=v2/'public'/'cao_son.gpkg'; put(cs,inp/'TC07')
rs=compare_suite('TC07',[cs]); expected=[737543,2328457,738548,2329544]
assert len(rs)==2
assertions=[('zone_e_marks',layer(rs[('cao_son.gpkg','zone_e_marks')]),[12,'EPSG:3405',expected]),('zone_e',layer(rs[('cao_son.gpkg','zone_e')]),[1,'EPSG:3405',expected])]
ds=ogr.Open(str(cs),0); l=ds.GetLayerByName('zone_e'); feat=l.GetNextFeature(); area=feat.GetGeometryRef().GetArea()
report['TC07']['area_reference_only']={'derived_m2':area,'published_m2':515100,'difference_m2':area-515100}
report['TC07']['checks'].extend({'field':k,'actual':a,'expected':e,'pass':a==e} for k,a,e in assertions)
report['TC07']['pass']=report['TC07']['pass'] and all(a==e for _,a,e in assertions)
for c,p in [('TC08_V2',v2/'cases'/'v2_missing_crs.shp'),('TC08_V2',v2/'controls'/'kh_marks.shp'),('TC08_V3',v2/'controls'/'v3_empty_layer.gpkg')]: put(p,inp/c)
rs,z=invoke('TC08_V2')
checks('TC08_V2',[('missing',[(r['statistics']['feature_count'],r['spatial_reference']['epsg_code'],rule(r)) for k,r in rs.items() if k[0]=='v2_missing_crs.shp'],[(11,None,[('R01','WARNING'),('RV06','WARNING')])]),('control',[(r['statistics']['feature_count'],r['spatial_reference']['epsg_code']) for k,r in rs.items() if k[0]=='kh_marks.shp'],[(11,'EPSG:3405')])])
rs=compare_suite('TC08_V3',[v2/'controls'/'v3_empty_layer.gpkg'])
for case,paths in [('TC08_V1',[v2/'cases'/'v1_swapped.geojson',v2/'controls'/'nd_mark.geojson']),('TC08_V4',[v2/'cases'/'v4_nodata_b08.tif',v2/'public'/'na_duong_s2_20241031.tif'])]:
    for p in paths: put(p,inp/case)
    rs,z=invoke(case)
    z['diagnostic_only']={k[0]:{'extent':ext(r),'rules':rule(r),'band1':rr(r)} for k,r in rs.items()}
    if case.endswith('V4'):
        valid={}
        for p in paths:
            ds=gdal.Open(str(p)); b=ds.GetRasterBand(4); a=b.ReadAsArray(); nd=b.GetNoDataValue()
            valid[p.name]=int((~(np.isnan(a)|(a==nd if nd is not None else False))).sum())
        z['reference_only_band4_valid']=valid
src_unchanged=all(sha(Path(k))==v for k,v in sources.items())
jwrite(run/'EVIDENCE.json',{'commit':head,'branch':git('branch','--show-current'),'runtime':{'python':sys.version,'gdal':gdal.VersionInfo('--version'),'numpy':np.__version__},'snapshot_sha256':apphash,'source_sha256':sources,'source_files_unchanged':src_unchanged,'cases':report})
for c,r in report.items():
    fails=[(x['field'],x['actual'],x['expected']) for x in r.get('checks',[]) if not x['pass']]
    print(c,r.get('pass','DIAGNOSTIC'),len(r.get('checks',[])),r['exit'],r['unchanged'],fails)
print('source_unchanged',src_unchanged)
