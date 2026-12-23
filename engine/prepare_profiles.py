import json, pathlib, shutil
root=pathlib.Path(__file__).parent
res=root/'OrcaSlicer/resources'
out=root.parent/'assets/engine'
index={}
for p in (res/'profiles').rglob('*.json'):
 try:
  d=json.loads(p.read_text(encoding='utf-8-sig')); kind=d.get('type'); name=d.get('name',p.stem)
  if kind in ('machine','process','filament'):
   index.setdefault((kind,name),[]).append((p,d))
 except (ValueError,OSError):pass
def flatten(kind,name,seen=()):
 if name in seen:raise ValueError('cycle '+name)
 options=index.get((kind,name))
 if not options:raise ValueError('missing '+kind+' '+name)
 p,d=next((x for x in options if '/BBL/' in str(x[0])),options[0])
 result={}
 if d.get('inherits'):result.update(flatten(kind,d['inherits'],seen+(name,)))
 for item in d.get('include',[]):result.update(flatten(kind,item,seen+(name,)))
 result.update(d)
 for key in ('inherits','include','instantiation','setting_id','base_id','is_custom_defined'):result.pop(key,None)
 result['name']=name;result['type']=kind;result['from']='User'
 return result
for model in ('A1','H2C'):
 for kind,name,dest in [('machine',f'Bambu Lab {model} 0.4 nozzle',f'{model}-machine'),('process',f'0.20mm Standard @BBL {model}',f'{model}-process')]+ [('filament',f'Generic {m} @BBL {model}',f'{model}-{m}') for m in ('PLA','ABS','ASA','PETG','TPU')]:
  data=flatten(kind,name)
  p=out/'profiles'/(dest+'.json');p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2))
  print(dest,len(data), 'start' if 'machine_start_gcode' in data else '')
for folder in ('info','flush'):
 shutil.copytree(res/folder,out/'resources'/folder,dirs_exist_ok=True)
