import glob,re,json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'deps'))
import ctranslate2, sentencepiece
base=os.path.join(os.path.dirname(__file__),'model','translate-ru_en-1_9')
sp=sentencepiece.SentencePieceProcessor(model_file=os.path.join(base,'sentencepiece.model'))
tr=ctranslate2.Translator(os.path.join(base,'model'),device='cpu',inter_threads=2,intra_threads=2)
strings=set()
for p in glob.glob('src/ru/mobile/slicer/*.java'):
 s=open(p).read()
 for token in re.findall(r'"(?:\\.|[^"\\])*"',s):
  if not re.search('[А-Яа-яЁё]',token):continue
  try:a=json.loads(token)
  except:continue
  # Exclude regex patterns and code/config fragments; still all visible literals.
  if len(a)<1000:strings.add(a)
keys=sorted(strings)
out={}
for i in range(0,len(keys),32):
 batch=keys[i:i+32]
 core=[s.strip() for s in batch]
 encoded=[sp.encode(s,out_type=str) for s in core]
 result=tr.translate_batch(encoded,beam_size=3,max_decoding_length=256)
 for k,rr in zip(batch,result):
  t=sp.decode(rr.hypotheses[0]).strip()
  lead=k[:len(k)-len(k.lstrip())];tail=k[len(k.rstrip()):]
  if re.search('[А-Яа-яЁё]',t) or not t:t=k.strip()
  out[k]=lead+t+tail
 print(i+len(batch),len(keys),flush=True)
os.makedirs('assets/locale',exist_ok=True)
with open('assets/locale/en.json','w') as f:json.dump(out,f,ensure_ascii=False,indent=1)
