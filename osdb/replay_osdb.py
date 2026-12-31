from score import *
from target import source
from refine import expand
def replay(tag):
 if tag.startswith('mask-'):
    return source(int(tag[5:]))
 return expand(json.loads(tag))
if __name__=='__main__':
 s=replay(sys.argv[1])
 publish(s,encode(s),sys.argv[2])
