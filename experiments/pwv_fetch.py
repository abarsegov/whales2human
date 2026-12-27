"""Bounded range retrieval of one-second S09 Tetra chunks for offline replay."""
import concurrent.futures
import hashlib
import http.client
import io
import os
import re
import sys
import tempfile
import threading
from collections import defaultdict
from pathlib import Path

import h5py
import numpy as np

HOST = 'libdrive.ethz.ch'
PREFIX = '/public.php/dav/files/teraP2NGnZWWSAi/Recordings/'
BLOCK = 4096
PER_FILE = 48 * 1024 * 1024
RAW_SIZE = 400000
_NAME = re.compile(r'\d{4}-\d{2}-\d{2}--\d{2}-\d{2}-\d{2}--\d{2}-\d{2}-\d{2}\.hdf5\Z')


def _validate(name, station, channel, second):
    if not isinstance(name, str) or not _NAME.fullmatch(name):
        raise ValueError('invalid recording name')
    if station not in ('A', 'B', 'C', 'D') or channel not in ('A', 'B', 'C', 'Top'):
        raise ValueError('invalid station or channel')
    if isinstance(second, bool) or not isinstance(second, int) or second < 0:
        raise ValueError('second must be a nonnegative integer')


def path(cache, name, station, channel, second):
    _validate(name, station, channel, second)
    return Path(cache) / name / ('Rec-' + station) / ('Tetra-' + channel) / (str(second) + '.f32le')


def _atomic(target, data):
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.partial-', dir=target.parent)
    try:
        with os.fdopen(fd, 'wb') as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, target)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _valid(p):
    try:
        data = p.read_bytes()
        digest = p.with_name(p.name + '.sha256').read_text(encoding='ascii').strip()
        return len(data) == RAW_SIZE and hashlib.sha256(data).hexdigest() == digest
    except (OSError, UnicodeError):
        return False


class _Budget:
    def __init__(self, limit):
        self.limit = limit
        self.used = 0
        self.lock = threading.Lock()

    def reserve(self, n):
        with self.lock:
            if n < 0 or self.used + n > self.limit:
                raise RuntimeError('network byte budget exceeded')
            self.used += n


class _Client:
    def __init__(self, name, budget):
        self.url = PREFIX + name
        self.budget = budget
        self.conn = http.client.HTTPSConnection(HOST, timeout=35)
        self.size = None

    def get(self, start, length):
        if start < 0 or length <= 0 or length > 1024 * 1024:
            raise ValueError('invalid range')
        for attempt in range(3):
            self.budget.reserve(length)  # Include retry traffic in the bound.
            try:
                end = start + length - 1
                self.conn.request('GET', self.url, headers={'Range': f'bytes={start}-{end}'})
                resp = self.conn.getresponse()
                if resp.status != 206:
                    raise IOError(f'HTTP {resp.status}, expected 206')
                value = resp.getheader('Content-Range', '')
                m = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', value)
                if not m:
                    raise IOError('invalid Content-Range')
                lo, hi, size = map(int, m.groups())
                expected_end = min(end, size - 1)
                if lo != start or hi != expected_end or hi < lo or (self.size is not None and size != self.size):
                    raise IOError('range or file size mismatch')
                data = resp.read(length + 1)
                if len(data) != hi - lo + 1:
                    raise IOError('truncated or oversized response')
                self.size = size
                return data
            except (OSError, http.client.HTTPException):
                self.conn.close()
                if attempt == 2:
                    raise
        raise AssertionError('unreachable')

    def close(self):
        self.conn.close()


class _Remote(io.RawIOBase):
    def __init__(self, name, budget):
        self.client = _Client(name, budget)
        self.pos = 0
        self.first = self.client.get(0, BLOCK)
        self.meta = {}
        self.size = self.client.size

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        if whence not in (0, 1, 2):
            raise ValueError('invalid whence')
        pos = (0, self.pos, self.size)[whence] + offset
        if pos < 0:
            raise ValueError('negative seek')
        self.pos = pos
        return pos

    def readinto(self, buf):
        length = min(len(buf), self.size - self.pos)
        if length <= 0:
            return 0
        key = self.pos, length
        if self.pos + length <= len(self.first):
            data = self.first[self.pos:self.pos + length]
        elif key in self.meta:
            data = self.meta[key]
        else:
            data = self.client.get(self.pos, length)
            if length <= 16384:
                self.meta[key] = data
        if len(data) != length:
            raise IOError('short read')
        buf[:length] = data
        self.pos += length
        return length


    def close(self):
        self.client.close()
        super().close()


def _decode(data):
    # Let HDF5 check Fletcher32 and undo deflate and byte shuffle in order.
    with h5py.File(io.BytesIO(), 'w') as h:
        ds = h.create_dataset('audio', (100000,), dtype='<f4', chunks=(100000,),
                              shuffle=True, compression='gzip', compression_opts=1,
                              fletcher32=True)
        ds.id.write_direct_chunk((0,), data, filter_mask=0)
        return ds[:].astype('<f4', copy=False).tobytes()


def _file(task):
    cache, name, group = task
    missing = [j for j in group if not _valid(path(cache, *j))]
    if not missing:
        return name, 0
    budget = _Budget(PER_FILE)
    print(name, len(missing), "chunks needed", file=sys.stderr, flush=True)
    with _Remote(name, budget) as stream, h5py.File(stream, "r") as h:
        datasets = {}
        for index, job in enumerate(missing, 1):
            _, station, channel, second = job
            key = station, channel
            if key not in datasets:
                ds = h[f"recorders/Rec-{station}/channels/Tetra-{channel}"]
                fl = ds.id.get_create_plist()
                if [fl.get_filter(k)[0] for k in range(fl.get_nfilters())] != [2, 1, 3]:
                    raise ValueError("unsupported filter sequence")
                if ds.ndim != 1 or ds.dtype != np.dtype("<f4") or ds.chunks != (100000,):
                    raise ValueError("unexpected dataset layout")
                datasets[key] = ds
            # HDF5 locates just this slice, then checks Fletcher32, inflates and unshuffles.
            data = datasets[key][second*100000:(second+1)*100000]
            if data.size != 100000 or not np.isfinite(data).all():
                raise ValueError("invalid audio")
            raw = data.astype("<f4", copy=False).tobytes()
            target = path(cache, *job)
            _atomic(target, raw)
            _atomic(target.with_name(target.name + ".sha256"),
                    (hashlib.sha256(raw).hexdigest()+"\n").encode("ascii"))
            if index % 32 == 0:
                print(name, index, "received", budget.used, file=sys.stderr, flush=True)
    return name, budget.used


def fetch(cache, jobs):
    """Use at most three connections and 48 MiB per file including all retries."""
    jobs = list(jobs)
    if len(set(jobs)) != len(jobs):
        raise ValueError("duplicate chunk request")
    grouped = defaultdict(list)
    for job in jobs:
        _validate(*job)
        grouped[job[0]].append(job)
    if len(grouped) > 5:
        raise ValueError("unexpected number of files")
    tasks = [(cache, name, group) for name, group in sorted(grouped.items())]
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as workers:
        for name, used in workers.map(_file, tasks):
            print(name, used, "reserved bytes including retries", file=sys.stderr, flush=True)
