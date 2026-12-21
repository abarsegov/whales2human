"""Reassemble only two public ZIP members obtained by byte ranges, with hashes."""
import hashlib
from pathlib import Path
import runpy
import struct
import zlib
import zipfile

wanted = runpy.run_path(str(Path(__file__).with_name("attachment_origin.py")))["S06"]
idx = Path("s06-index.bin")
with zipfile.ZipFile(idx) as z,idx.open("rb") as stream:
    info = zipfile._EndRecData(stream)
    delta = info[zipfile._ECD_OFFSET]-z.start_dir
    items = {Path(f.filename).name:f for f in z.infolist() if Path(f.filename).name in wanted}
    assert set(items)==set(wanted)
    for name,digest in wanted.items():
        item = items[name]
        start = delta+item.header_offset
        file = Path("s06-"+name[8]+".bin")
        print(name,start,start+item.compress_size+1023,file)
        if not file.exists():
            continue
        block = file.read_bytes()
        assert block[:4]==b"PK\x03\x04" and item.compress_type==8
        n,k = struct.unpack_from("<HH",block,26)
        assert block[30:30+n].endswith(name.encode())
        j = 30+n+k
        data = zlib.decompress(block[j:j+item.compress_size],-15)
        assert len(data)==item.file_size and zlib.crc32(data)==item.CRC
        assert hashlib.sha256(data).hexdigest()==digest
        path = Path(name)
        if not path.exists():
            path.write_bytes(data)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
        print("verified",name,item.file_size)
