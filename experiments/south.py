U = 1 << 32
H = U >> 1
Q = U >> 2
R = 3 * Q
K = U - 1

def _vi(n):
  out = bytearray()
  while n >= 128:
    out.append(n & 127 | 128)
    n >>= 7
  out.append(n)
  return out

def _rv(buf):
  n = shift = pos = 0
  while True:
    if pos == len(buf):
      raise ValueError('invalid packet length')
    b = buf[pos]
    pos += 1
    n |= (b & 127) << shift
    if b < 128:
      return (n, pos)
    shift += 7

class _W:

  def __init__(self):
    self.lo = 0
    self.hi = K
    self.pend = 0
    self.buf = bytearray()
    self.part = 0
    self.nb = 0

  def _emit(self, bit):
    self.part = self.part << 1 | bit
    self.nb += 1
    if self.nb == 8:
      self.buf.append(self.part)
      self.part = self.nb = 0

  def bit(self, mod, bit):
    (a, b) = mod
    cut = self.lo + (self.hi - self.lo + 1) * a // (a + b) - 1
    if bit:
      self.lo = cut + 1
    else:
      self.hi = cut
    while True:
      if self.hi < H:
        lead = 0
      elif self.lo >= H:
        lead = 1
        self.lo -= H
        self.hi -= H
      elif self.lo >= Q and self.hi < R:
        self.pend += 1
        self.lo -= Q
        self.hi -= Q
        self.lo = self.lo << 1 & K
        self.hi = (self.hi << 1 | 1) & K
        continue
      else:
        break
      self._emit(lead)
      while self.pend:
        self._emit(1 - lead)
        self.pend -= 1
      self.lo = self.lo << 1 & K
      self.hi = (self.hi << 1 | 1) & K
    _up(mod, bit)

  def finish(self):
    self.pend += 1
    lead = int(self.lo >= Q)
    self._emit(lead)
    while self.pend:
      self._emit(1 - lead)
      self.pend -= 1
    if self.nb:
      self.buf.append(self.part << 8 - self.nb)
    return bytes(self.buf)

class _D:

  def __init__(self, buf):
    self.buf = buf
    self.pos = 0
    self.part = 0
    self.nb = 0
    self.lo = 0
    self.hi = K
    self.code = 0
    for _ in range(32):
      self.code = self.code << 1 | self._next()

  def _next(self):
    if not self.nb:
      if self.pos >= len(self.buf):
        return 0
      self.part = self.buf[self.pos]
      self.pos += 1
      self.nb = 8
    self.nb -= 1
    return self.part >> self.nb & 1

  def bit(self, mod):
    (a, b) = mod
    cut = self.lo + (self.hi - self.lo + 1) * a // (a + b) - 1
    bit = int(self.code > cut)
    if bit:
      self.lo = cut + 1
    else:
      self.hi = cut
    while True:
      if self.hi < H:
        pass
      elif self.lo >= H:
        self.lo -= H
        self.hi -= H
        self.code -= H
      elif self.lo >= Q and self.hi < R:
        self.lo -= Q
        self.hi -= Q
        self.code -= Q
      else:
        break
      self.lo = self.lo << 1 & K
      self.hi = (self.hi << 1 | 1) & K
      self.code = self.code << 1 & K | self._next()
    _up(mod, bit)
    return bit

def _up(mod, bit):
  mod[bit] += 1
  if mod[0] + mod[1] >= 16384:
    mod[0] = mod[0] + 1 >> 1
    mod[1] = mod[1] + 1 >> 1

class _M:

  def __init__(self):
    self.bits = [[1, 1] for _ in range(9)]
    self.ls = [[[1, 1] for _ in range(44)] for _ in range(4)]
    self.pay = [[1, 1] for _ in range(43)]
    self.sc = [0] * 4
    self.ld = 0
    self.ld2 = 0
    self.bb = [0, 0]
    self.pb = 2
    self.pb2 = 2

  def cands(self, bit):
    return (0, self.ld, self.ld2, self.bb[bit])

  def pick(self):
    return min(range(4), key=self.sc.__getitem__)

  def num(self, ac, val, md, read=False):
    models = self.ls[md]
    if read:
      ln = 0
      while ac.bit(models[ln]):
        ln += 1
        if ln > 42:
          raise ValueError('invalid integer')
      val = 0 if ln == 0 else 1
      for i in range(ln - 1):
        val = val << 1 | ac.bit(self.pay[i])
      return val
    ln = val.bit_length()
    if ln > 42:
      raise ValueError('time interval exceeds codec range')
    for i in range(ln):
      ac.bit(models[i], 1)
    ac.bit(models[ln], 0)
    for i in range(ln - 2, -1, -1):
      ac.bit(self.pay[ln - 2 - i], val >> i & 1)

  def step(self, bit, dt):
    ps = self.cands(bit)
    for (i, pr) in enumerate(ps):
      dif = dt - pr
      val = dt if i == 0 else 2 * dif if dif >= 0 else -2 * dif - 1
      self.sc[i] = (15 * self.sc[i] + 256 * (val.bit_length() + 1)) // 16
    self.ld2 = self.ld
    self.ld = dt
    self.bb[bit] = dt
    self.pb2 = self.pb
    self.pb = bit

def encode(events):
  ac = _W()
  mod = _M()
  pt = 0
  cnt = 0
  for (tm, bit) in events:
    if not isinstance(tm, int) or not 0 <= tm <= 1 << 40 or bit not in (0, 1):
      raise ValueError('invalid event')
    dt = tm - pt
    if dt < 0:
      raise ValueError('events must be sorted')
    ac.bit(mod.bits[mod.pb * 3 + mod.pb2], bit)
    md = mod.pick()
    pr = mod.cands(bit)[md]
    dif = dt - pr
    val = dt if md == 0 else 2 * dif if dif >= 0 else -2 * dif - 1
    mod.num(ac, val, md)
    mod.step(bit, dt)
    pt = tm
    cnt += 1
  return bytes(_vi(cnt)) + (ac.finish() if cnt else b'')

def decode(packet):
  (cnt, st) = _rv(packet)
  if cnt == 0:
    return []
  ac = _D(packet[st:])
  mod = _M()
  events = []
  tm = 0
  for _ in range(cnt):
    bit = ac.bit(mod.bits[mod.pb * 3 + mod.pb2])
    md = mod.pick()
    val = mod.num(ac, None, md, read=True)
    pr = mod.cands(bit)[md]
    if md == 0:
      dt = val
    else:
      dif = val // 2 if val % 2 == 0 else -(val + 1) // 2
      dt = pr + dif
    if dt < 0:
      raise ValueError('invalid time interval')
    tm += dt
    if tm > 1 << 40:
      raise ValueError('time exceeds codec range')
    events.append((tm, bit))
    mod.step(bit, dt)
  return events
