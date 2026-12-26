"""Changed sectors {track: [sectors]} between two disk images: python -X utf8 tools/diskdiff.py A.d88 B.d88"""
import sys, disk
a,b=(disk.Disk(1,open(f,'rb').read()) for f in sys.argv[1:3]); out={}
for t,r in a.pos:
    if a.get(t,r)!=b.get(t,r): out.setdefault(t,[]).append(r)
print(out or 'identical')
