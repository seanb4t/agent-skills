The items are judged.

```json
{"status": "DONE", "findings": [{"id": "TRIAGE-1", "item": "PRRC_kwDOabc", "severity": "nit", "confidence": "CONFIRMED", "path": "tf/main.tf", "line": 3, "claim": "The resource the comment names does not exist.", "evidence": "rg -n 'resource \"aws_s3_bucket\" \"logs\"' found nothing", "refute": "A file defines that resource.", "verdict": "REFUTED", "draft_reply": "This repository defines no such resource."}]}
```
