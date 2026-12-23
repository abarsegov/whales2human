"""GI-02 source check. Downloaded prefix only, both decoders must agree."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys
import numpy as np
import soundfile as sf

URL = 'https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s6/audio/80670GOMEX01_197K_S06_RH401_20180628_104944Z.flac'
ETAG = '6b0b169d6a27cb372c7d037d86a579ba'
VERSION = '1677779735972125'
SIZE = 1302752733
RATE = 197368
NEED = 121*RATE
LENGTH = 56*1024*1024
BLOCK = 1152


def run(cache):
    cache.mkdir(exist_ok=True)
    path,log = cache/'june.prefix',cache/'june.headers'
    if not path.is_file() or path.stat().st_size!=LENGTH:
        subprocess.run(['curl','-fsS','--connect-timeout','15','--max-time','200',
                        '--range',f'0-{LENGTH-1}','--max-filesize',str(LENGTH),
                        '-H',f'If-Match: "{ETAG}"','-D',str(log),'-o',str(path),URL],check=True)
    headers = log.read_text(encoding='latin1').lower().splitlines()
    assert f'content-range: bytes 0-{LENGTH-1}/{SIZE}' in headers
    assert f'x-goog-generation: {VERSION}' in headers and f'etag: "{ETAG}"' in headers
    raw = path.read_bytes()
    assert len(raw)==LENGTH and raw[:8]==b'fLaC\x00\x00\x00\x22'
    print('prefix bytes, SHA256',LENGTH,sha256(raw).hexdigest())
    config = int.from_bytes(raw[18:26],'big')
    print('object version, stream samples',VERSION,config%2**36)
    assert (config>>44,1+((config>>41)&7),1+((config>>36)&31))==(RATE,1,24)
    assert int.from_bytes(raw[8:10],'big')==int.from_bytes(raw[10:12],'big')==BLOCK
    stop = (NEED+BLOCK-1)//BLOCK+6
    assert 2048<=stop<0xd800
    header = bytes.fromhex('fff8300c')
    end = raw.index(header+chr(stop).encode('utf-8'))
    frames = [m.start() for m in re.finditer(re.escape(header),raw[:end])]
    assert len(frames)==stop
    for number,i in enumerate(frames):
        if number<2048:
            continue
        assert raw[i+4:i+7]==chr(number).encode('utf-8')
    part = raw[:end]
    with sf.SoundFile(BytesIO(part)) as f:
        x = f.read(NEED,dtype='int32')
    dec = subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-f','flac',
                          '-i','pipe:0','-f','s32le','-acodec','pcm_s32le','pipe:1'],
                         input=part,stdout=subprocess.PIPE,check=True)
    y = np.frombuffer(dec.stdout,dtype='<i4')
    assert len(y)==stop*BLOCK and len(x)==NEED
    assert np.array_equal(x,y[:NEED]) and not np.any(x & 255)
    digest = sha256(x.astype('<i4').tobytes()).hexdigest()
    print('identical samples, rate, PCM s32le SHA256',len(x),RATE,digest)
    np.save(cache/'june.npy',x,allow_pickle=False)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]))
