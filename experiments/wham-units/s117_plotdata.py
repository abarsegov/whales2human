"""Display the least favorable result in every two-by-two block of cut positions."""
from pathlib import Path
import json,sys
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s117_score import ARMS,tails,digest


def main():
    assert json.loads((P/'s117-ledger.json').read_bytes())['outputs']['s117-votes.npy']==digest('s117-votes.npy')
    data=np.load(P/'s117-votes.npy',allow_pickle=False).astype(int)
    ref=json.loads((P/'s117-gates.json').read_bytes())['arms']
    table,values,limit=tails(720)
    classes=np.array([1 if m*10**20<=2**720 else 2 if m*10**8<=2**720 else
                      3 if m*80<=2**720 else 4 for m in values],np.uint8)
    grid=np.zeros((3,360,360),np.uint8)
    x,y=np.triu_indices(719,1)
    stats=[]
    for j,a in enumerate('HDK'):
        v=data[ARMS.index(a)]
        w,l=v[:,:,0],v[:,:,1]
        ranks=table[w+l,np.minimum(w,l)].max(0)
        valid=(w[0]-l[0])*(w[1]-l[1])>0
        color=np.where(valid,classes[ranks],4)
        assert int((color<=3).sum())==ref[a]['both'] and (color[:720]<=3).all()
        assert ((color<=3)==((ranks<=limit)&valid)).all()
        stats.append(int((color[720:]==4).sum()))
        np.maximum.at(grid[j],(359-(y+1)//2,(x+1)//2),color[720:])
    assert stats==[0,31773,11265]
    path=P/'s117-grid.bin'
    if path.exists():
        assert path.read_bytes()==grid.tobytes()
    else:
        with path.open('xb') as f:
            f.write(grid.tobytes())
    print('PASS S117 grid',stats)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
