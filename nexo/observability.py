"""Trazas locales sin preguntas, respuestas, direcciones IP ni credenciales."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import Counter
import json
import math
import statistics
import threading
import time
import uuid
from .core import ROOT, answer

LOG = ROOT / '.runtime/traces.jsonl'
LOCK = threading.Lock()

def record(event, path=LOG):
    path = Path(path)
    with LOCK:
        path.parent.mkdir(parents=True, exist_ok=True)
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        rows = read_events(path)
        rows = [r for r in rows if datetime.fromisoformat(r['timestamp']) >= cutoff][-999:]
        rows.append(event)
        temp = path.with_suffix('.tmp')
        temp.write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in rows), encoding='utf-8')
        temp.replace(path)

def read_events(path=LOG):
    if not Path(path).exists():
        return []
    rows = []
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        try:
            row = json.loads(line)
            if isinstance(row, dict) and 'timestamp' in row:
                rows.append(row)
        except (ValueError, TypeError):
            continue
    return rows

def observed_answer(question, history=None, mode='documental', *, path=LOG, case_id=None, run_id=None):
    event = {'trace_id': uuid.uuid4().hex, 'timestamp': datetime.now(timezone.utc).isoformat(),
             'mode': mode if mode in ('llm','documental') else 'invalid', 'case_id': case_id,
             'run_id': run_id, 'status': 'error', 'error_type': None}
    start = time.perf_counter()
    try:
        result = answer(question, history, mode)
        event.update(status=result['status'], sources=[s['id'] for s in result['sources']],
                     corpus_sha256=result['corpus_sha256'], stages=result.get('timings_ms', {}))
        generation = result.get('generation') or {}
        event['model'] = generation.get('model')
        event['output_tokens'] = generation.get('eval_count')
        event['input_tokens'] = generation.get('prompt_eval_count')
        result['trace_id'] = event['trace_id']
        return result
    except Exception as exc:
        event['error_type'] = type(exc).__name__
        raise
    finally:
        event['latency_ms'] = round((time.perf_counter()-start)*1000, 3)
        try:
            record(event, path)
        except OSError:
            # La indisponibilidad del almacenamiento no altera la respuesta.
            import warnings
            warnings.warn('No se pudo guardar la traza local.', RuntimeWarning)

def summarize(rows):
    times = sorted(r['latency_ms'] for r in rows)
    n = len(rows)
    states = Counter(r['status'] for r in rows)
    return {'count': n, 'median_ms': statistics.median(times) if n else None,
            'p95_ms': times[max(0,math.ceil(n*.95)-1)] if n else None,
            'error_rate': states['error']/n if n else None,
            'review_rate': states['revision_requerida']/n if n else None,
            'states': dict(states), 'errors': dict(Counter(r['error_type'] for r in rows if r.get('error_type')))}

def dashboard_data():
    live = read_events()
    runs = []
    for path in sorted((ROOT/'evidencias').glob('observabilidad_*.json')):
        runs.append(json.loads(path.read_text(encoding='utf-8')))
    return {'live': summarize(live), 'traces': list(reversed(live[-50:])), 'runs': runs}
