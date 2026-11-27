"""Offline examination of intact FIRs with the public research P-256 key."""
import argparse
import bz2
import hashlib
import json
import lzma
from pathlib import Path
import struct
import zlib
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, utils
from fir_layout import layout, read_fir

# Public verification point from lclevy/d8_oracle, d810_verif.py a9853309.
POINT = bytes.fromhex("045e3b144079d39dc0ef01e72cb8d5eba8c4bec6f95b00bd0393d914f146c16330"
                      "de731d6c646d5b648c1e4db8c1f36752ef41aefa71173c8deabb395a38521220")
KEY = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), POINT)


def signatures(data):
    layout(data)
    if struct.unpack_from("<I", data, 0x44)[0] != 4:
        raise ValueError("Unexpected signature directory")
    regions = [struct.unpack_from("<II", data, 0x48+8*i) for i in range(4)]
    output = []
    for group, pieces in enumerate((regions[:3], regions[3:])):
        digest = hashlib.sha256()
        for start,length in pieces:
            if start+length > len(data):
                raise ValueError("Region outside file")
            digest.update(memoryview(data)[start:start+length])
        components = []
        for idx in range(2):
            offset = 0x68+36*(group*2+idx)
            length = struct.unpack_from("<I",data,offset)[0]
            if not 1 <= length <= 32:
                raise ValueError("Unsupported signature shape")
            components.append(int.from_bytes(data[offset+4:offset+4+length],"big"))
        try:
            KEY.verify(utils.encode_dss_signature(*components),digest.digest(),
                       ec.ECDSA(utils.Prehashed(hashes.SHA256())))
            valid = True
        except InvalidSignature:
            valid = False
        output.append(dict(regions=pieces,sha256=digest.hexdigest(),valid_under_test_key=valid))
    return output


def compression(prefix):
    """Test stream starts only. Cap input, decoder memory and output."""
    result = {}
    for name,decoder in [
        ("zlib",zlib.decompressobj()),("gzip",zlib.decompressobj(31)),
        ("bzip2",bz2.BZ2Decompressor()),
        ("xz",lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=64<<20))]:
        try:
            output = decoder.decompress(prefix[:65536],65536)
            result[name] = dict(output_bytes=len(output),eof=decoder.eof)
        except (OSError, zlib.error, lzma.LZMAError):
            result[name] = "decoder rejected prefix"
    return result


def inspect(path):
    data=read_fir(path)
    model=struct.unpack_from("<I",data)[0]
    info=dict(sha256=hashlib.sha256(data).hexdigest(),model=hex(model))
    try:
        info["signatures"]=signatures(data)
    except ValueError as error:
        info["signature_format_error"]=str(error)
    info["body_prefixes"]={name:compression(data[start:min(end,start+65536)])
                           for name,start,end in layout(data) if name.startswith("body")}
    return info


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="+",type=Path)
    args=p.parse_args()
    print(json.dumps({f.name:inspect(f) for f in args.files},indent=2))
