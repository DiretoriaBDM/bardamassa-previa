import struct,json,gzip,numpy as np
def le(f='cena.bin',R='pv2'):
    b=gzip.open(f'{R}/caminhada/{f}').read();n=struct.unpack('<I',b[:4])[0];return json.loads(b[4:4+n]),bytearray(b[4+n:])
def M(J,B,I):o,l=I['M'][1:3];return np.frombuffer(bytes(B[o:o+l]),np.float32).reshape(-1,3,4).copy()
