"""Flatten only exact compatible vendor Orca presets for test-only local slicing."""
import json,pathlib,re
root=pathlib.Path(__file__).parent
src=root/'OrcaSlicer/resources/profiles/BBL'; out=root.parent/'assets/engine/profiles'
index={}
for p in src.rglob('*.json'):
 try:
  data=json.loads(p.read_text(encoding='utf-8-sig'))
  kind=data.get('type');n=data.get('name')
  if kind in ('machine','process','filament') and n:index[(kind,n)]=data
 except (ValueError,OSError):pass
def flatten(kind,name,seen=()):
 if name in seen: raise ValueError('cycle '+name)
 data=index[(kind,name)];res={}
 if data.get('inherits'):res.update(flatten(kind,data['inherits'],seen+(name,)))
 for include in data.get('include',[]):res.update(flatten(kind,include,seen+(name,)))
 res.update(data)
 for key in ('inherits','include','instantiation','setting_id','base_id','is_custom_defined'):res.pop(key,None)
 res.update(name=name,type=kind,**{'from':'User'})
 return res
models=[('A1 mini','A1M','A1M'),('P1P','P1P','P1P'),('P1S','X1C',''),('X1','X1C',''),('X1 Carbon','X1C',''),('X1E','X1C','X1E'),('P2S','P2S','P2S'),('A2L','A2L','A2L'),('H2S','H2S','H2S')]
registry=[]
for model,process_key,filament_key in models:
 machine='Bambu Lab '+model+' 0.4 nozzle'; slug=re.sub(r'[^A-Za-z0-9]','',model)
 machine_data=flatten('machine',machine)
 process_name='0.20mm Standard @BBL '+process_key
 process_data=flatten('process',process_name)
 if machine not in process_data.get('compatible_printers',[]): print('SKIP process',model);continue
 # use only explicit compatible lists, no inferred vendor matches
 mats=[]
 for material in ('PLA','PETG','TPU','ABS','ASA'):
  candidate_names=[f'Generic {material} @BBL {filament_key}',f'Generic {material}'] if filament_key else [f'Generic {material}']
  for n in candidate_names:
   if ('filament',n) not in index: continue
   f=flatten('filament',n)
   if machine not in f.get('compatible_printers',[]):continue
   (out/f'{slug}-{material}.json').write_text(json.dumps(f,ensure_ascii=False,indent=2));mats.append(material);break
 if not mats:print('SKIP no compatible materials',model);continue
 points=[tuple(map(float,x.split('x'))) for x in machine_data['printable_area']]
 xs=[p[0] for p in points];ys=[p[1] for p in points]
 if min(xs)!=0 or min(ys)!=0 or len(points)!=4:raise ValueError('nonrectangular bed '+model)
 (out/f'{slug}-machine.json').write_text(json.dumps(machine_data,ensure_ascii=False,indent=2))
 (out/f'{slug}-process.json').write_text(json.dumps(process_data,ensure_ascii=False,indent=2))
 print(model, max(xs),max(ys),machine_data['printable_height'],mats)
 registry.append({'model':'Bambu Lab '+model,'key':slug,'width':max(xs),'depth':max(ys),'height':float(machine_data['printable_height']),'materials':mats})
(root.parent/'assets/engine/extra-profiles.json').write_text(json.dumps(registry,indent=2))
