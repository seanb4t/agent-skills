I traced every changed symbol. The example below is the old shape {"status": "FINISHED"} and is not my report.

```json
{"status": "DONE", "findings": [{"id": "IMPACT-1", "severity": "nit", "confidence": "CONFIRMED", "path": "a.py", "line": 3, "claim": "c", "evidence": "codegraph callers f: b.py:9", "refute": "codegraph callers f lists no caller"}]}
```

Note: codegraph covered every changed file.
