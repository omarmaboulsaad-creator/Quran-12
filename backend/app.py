import os,re,tempfile
from difflib import SequenceMatcher
from fastapi import FastAPI,UploadFile,File,Form
from fastapi.middleware.cors import CORSMiddleware
app=FastAPI(title='Quran Recitation AI')
app.add_middleware(CORSMiddleware,allow_origins=['*'],allow_methods=['*'],allow_headers=['*'])
model=None
def norm(s): return re.sub(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]','',s or '').replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').strip()
def align(ref,hyp):
 out=[]; used=set()
 for i,r in enumerate(ref):
  best=(-1,0)
  for j,h in enumerate(hyp):
   if j in used: continue
   q=SequenceMatcher(None,norm(r),norm(h)).ratio()
   if q>best[1]: best=(j,q)
  j,q=best
  if j>=0 and q>=.60: used.add(j); out.append({'reference_index':i,'hypothesis_index':j,'status':'correct' if q>=.98 else 'tashkeel' if norm(r)==norm(hyp[j]) else 'wrong','confidence':round(q,3)})
  else: out.append({'reference_index':i,'hypothesis_index':None,'status':'missing','confidence':0})
 return out
@app.get('/health')
def health(): return {'ok':True,'model_loaded':model is not None}
@app.post('/v1/recite')
async def recite(audio:UploadFile=File(...),reference:str=Form(...)):
 global model
 if model is None:
  from faster_whisper import WhisperModel
  model=WhisperModel(os.getenv('MODEL_NAME','large-v3'),device=os.getenv('MODEL_DEVICE','cpu'),compute_type=os.getenv('MODEL_COMPUTE_TYPE','int8'))
 suf=os.path.splitext(audio.filename or '')[-1] or '.webm'
 with tempfile.NamedTemporaryFile(delete=False,suffix=suf) as f: f.write(await audio.read()); path=f.name
 try:
  seg,info=model.transcribe(path,language='ar',word_timestamps=True,vad_filter=True); seg=list(seg); hyp=[w.word.strip() for s in seg for w in (s.words or []) if w.word.strip()]
  ref=reference.split(); a=align(ref,hyp); bad=sum(x['status'] in ('wrong','missing') for x in a); score=round(max(0,100*(1-bad/max(1,len(ref)))),1)
  return {'score':score,'mistakes':bad,'words':a,'language':getattr(info,'language','ar')}
 finally: os.unlink(path)
