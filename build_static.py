"""Bundle audited replay files in a single offline HTML document."""
from pathlib import Path
import json

root=Path(__file__).parent
results={p.stem:json.loads(p.read_text()) for p in sorted((root/"data").glob("*.json"))}
assert len(results)==24
page=(root/"replay.html").read_text(encoding="utf-8")
(root/"index.html").write_text(page.replace("/*DATA*/{}",json.dumps(results,separators=(",",":"))),encoding="utf-8")
