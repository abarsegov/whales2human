"""Stage two isolated S40 runs from pinned S39 methods. No data are copied."""
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parent
PINS={
    "s39_source.py": "8525b07778d14a46de38da6a54abc26dd7c8e3008f264ab73e76859118983569",
    "s39_select.py": "0f69c02dfd96c05519d186299c093d5ffa9da38619b7060711bef80bddae5eaa",
    "s39_collect.py": "19b9e56deb73d1e39346bbcbf0c19d1ef4778e6fec2b57238fd7b4669bb0b59b",
    "s39_propose.py": "4b3d786510ab9b6d49eec349bb46d4bd9e58abb6117914e15faaf94b5f7fd09b",
    "s39_forecast.py": "e104a3c10b86e7931c8a5d9e94532b37827d14df476d9287cbd41cfe0c34c993",
    "s39_score.py": "acd0836a606aecf54ff035f1be67bbb4dbf5bf9636b81183ee5bbac1eb33cc77",
    "s39_replay.py": "ad9247a9436481a0c25f3f0cf3a7b3b1aa748231e30fccfc1a182957942c2c96",
    "s39_check.py": "c1f12d4d32aeb5e4e5ec4d3004084f5da1aa9a84fae7d8f3758a79709622bcfa",
    "s39_diagnostic.py": "52577cc17ac8c8c10602ec46de4fb4ff9d3cd3198bacdc79d7391a608c9c43f8",
    "s39_handoff.py": "ac84d9e5dc2c7a707af29fcf1dc9f59ec8ac52e682546ac1dd8563152d651dcc",
    "s39_forecast_check.py": "b15c0a65ff952918abde5f28dcfba1efb956e1a3d5b165632d1fda2aacf66afa",
    "s39_preflight.py": "a0c54e44f049d339f2bb6f266e4b88c4fd016845c3df5c4fd708a1147720d85a",
    "s34_select.py": "54ebf51bce0dcfcc82639f4c24975e5c3982fefdf494886e08ee488f661fc749",
    "s34_propose.py": "d73ceca4f4d8de6b7b9d8b48051fb6fdc3bd466e75d00ab4ba68d683f1a3c624",
    "s34_check.py": "1f8e1793f4b2b7f4e8554d97e1575b3e2a0750312a9fcebd537f021bf3b25c1b",
    "s34_exact_check.py": "c8f18bae991944022b32b939ccc3f1b1fab7382aee9d321125b6ab660437689b",
    "s28_select.py": "3e95173c2811ad8f14ca0f654fadff5a982b348deb9fcad18ac032fcd76e0d50"
}
POLICIES=('s40-intact','s40-projected')


def main():
    files={}
    for name,pin in PINS.items():
        text=(ROOT/name).read_text(encoding='utf8')
        assert sha256(text.encode()).hexdigest()==pin, name
        if name in ('s39_collect.py','s39_source.py','s39_replay.py'):
            continue
        key=name.replace('s39_', 's40_')
        if name.startswith('s39_'):
            text=text.replace('s39','s40').replace('S39','S40')
            if name=='s39_check.py':
                text=text.replace("    fixed=meta('forecast-lock')","    fixed=meta('forecast-lock')\n    assert stamp['noise']==ref['noise']==ROOT.name")
        files[key]=text.encode()
    for key in ('s40_collect.py','s40_source.py','s40_replay.py'):
        files[key]=(ROOT/key).read_text(encoding='utf8').encode()
    assert len(files)==17
    for name in POLICIES:
        dst=ROOT/name
        assert not dst.is_symlink()
        dst.mkdir(exist_ok=True)
        for file,content in files.items():
            compile(content,file,'exec')
            p=dst/file
            if not p.exists():
                with p.open('xb') as f:
                    f.write(content)
            assert p.read_bytes()==content, p.name
    print('PASS 17 pinned stage files in each of two policies')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
