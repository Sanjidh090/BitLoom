"""Time a pinned archive with no other BitLoom jobs running."""
from score import *
import statistics,platform
p=P(sys.argv[1])
b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()==sys.argv[2]
rows=[validate(b) for _ in range(3)]
print(json.dumps(dict(sha256=rows[0]['sha256'],times=[r['decode_s'] for r in rows],median_s=statistics.median(r['decode_s'] for r in rows),ruby=sp.check_output(offline(['ruby','-v']),text=True).strip(),cpus=len(os.sched_getaffinity(0)),python=sp.check_output(offline(['python3','-V']),text=True).strip()),indent=2))
