# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Small file-backed interruption scenarios. This is an illustrative host, not a transaction engine."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
from test_tables import compile_rules, spec, DOC
import unittest


def decision(doc,group):
    fields=spec[group][1]
    run=compile_rules(doc,group,fields)
    def apply(*facts):
        return run(sum(1<<fields.index(f) for f in set(facts)))[0]
    return apply

def recover(doc,stop):
    R,G=decision(doc,'R'),decision(doc,'G')
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        operation='D1/P2/try-1'
        def save(state):
            (d/'state').write_text(json.dumps(state))
        def restore():return json.loads((d/'state').read_text())
        state={'remaining':2,'op':operation,'root':'D1/P2','accepted':[],'owner':'D1'}
        save(state)
        # Interrupt at the reservation, effect, receipt or acceptance record.
        if stop>=1:(d/'delivery').write_bytes(b'item\n')
        if stop>=2:(d/'receipt').write_text(json.dumps([operation,sha256(b'item\n').hexdigest()]))
        if stop>=3:(d/'acceptance').write_text('A1')
        if stop>=4:state.update(owner=None,accepted=['A1']);save(state)
        for replay in range(3):
            current=restore()
            assert current['remaining']==2 and current['op']==operation
            if not (d/'receipt').exists():
                if not replay:assert R('unknown','lookup')=='RECONCILE'
                assert R('unknown','no_route','lookup')=='HOLD'
                assert G('ordinary','incomplete','passed','same_revision')=='PENDING'
                assert current['owner']=='D1' and not current['accepted']
                continue
            assert json.loads((d/'receipt').read_text())==[operation,sha256((d/'delivery').read_bytes()).hexdigest()]
            assert G('ordinary','passed','same_revision','requires_fresh')=='PENDING'
            assert G('ordinary','passed','same_revision','requires_fresh','fresh_pass')=='ACCEPT'
            if not (d/'acceptance').exists():(d/'acceptance').write_text('A1')
            event=(d/'acceptance').read_text()
            if event not in current['accepted']:current['accepted'].append(event)
            current['owner']=None
            save(current)
        assert restore()['accepted']==(['A1'] if stop>=2 else [])
        assert ((d/'delivery').read_bytes() if (d/'delivery').exists() else b'')==(b'item\n' if stop>=1 else b'')

class Interruptions(unittest.TestCase):
    def test_three_restores_per_boundary(self):
        for stop in range(5):
            with self.subTest(boundary=stop):
                recover(DOC,stop)
