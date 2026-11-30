import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone, timedelta
from nexo.observability import observed_answer, read_events, record, summarize

class ObservabilityTests(unittest.TestCase):
    def test_trace_excludes_sensitive_text(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'trace.jsonl'
            result={'status':'respuesta_con_citas','sources':[{'id':'INT-01'}], 'corpus_sha256':'abc','generation':None}
            with patch('nexo.observability.answer', return_value=result):
                observed_answer('secreto@example.com',path=path)
            text=path.read_text()
            self.assertNotIn('secreto',text)
            self.assertNotIn('question',text)
            self.assertEqual(read_events(path)[0]['sources'],['INT-01'])

    def test_failure_is_recorded_and_reraised(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'trace.jsonl'
            with patch('nexo.observability.answer',side_effect=TimeoutError('secret')):
                with self.assertRaises(TimeoutError): observed_answer('pregunta',path=path)
            row=read_events(path)[0]
            self.assertEqual(row['error_type'],'TimeoutError')
            self.assertNotIn('secret',path.read_text())

    def test_retention_on_write(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'trace.jsonl'
            path.write_text(json.dumps({'timestamp':(datetime.now(timezone.utc)-timedelta(days=8)).isoformat()})+'\n')
            record({'timestamp':datetime.now(timezone.utc).isoformat(),'status':'error'},path)
            self.assertEqual(len(read_events(path)),1)

    def test_summary_separates_abstention_and_error(self):
        rows=[dict(status='sin_evidencia',latency_ms=1),dict(status='error',error_type='TimeoutError',latency_ms=9)]
        result=summarize(rows)
        self.assertEqual(result['error_rate'],.5)
        self.assertEqual(result['median_ms'],5)
        self.assertEqual(result['p95_ms'],9)
        self.assertIsNone(summarize([])['error_rate'])
