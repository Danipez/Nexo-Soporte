import json,os,sys,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from nexo.core import ROOT
from nexo.observability import observed_answer,read_events,summarize
run=uuid.uuid4().hex
path=ROOT/'.runtime'/f'faults-{run}.jsonl'
for case,question,mode in [('F01','','documental'),('F02','Recuperar acceso','llm')]:
 old=os.environ.get('OLLAMA_URL')
 try:
  if case=='F02':os.environ['OLLAMA_URL']='http://127.0.0.1:1'
  observed_answer(question,mode=mode,path=path,case_id=case,run_id=run)
 except Exception as exc:print(case,type(exc).__name__)
 finally:
  if old is None:os.environ.pop('OLLAMA_URL',None)
  else:os.environ['OLLAMA_URL']=old
rows=read_events(path)
(ROOT/'evidencias/fallos_controlados.json').write_text(json.dumps({'scenario':'Pruebas controladas; no mezclar con errores de uso normal','summary':summarize(rows),'traces':rows},ensure_ascii=False,indent=2),encoding='utf-8')
