"""Independent end-of-series audit. Run from a checkout with the four TARs restored."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
LIVE=ROOT/'live'
CASES={'D00':124416,'D15':124303,'D25':123957,'D35':123173}


def rows(name):
    with (DATA/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def col(table,key):
    return np.array([float(r[key]) for r in table])


def main():
    manifest=json.loads((ROOT/'manifest.json').read_text())
    checkpoints=rows('validated-checkpoints')
    assert len(manifest)==len(checkpoints)==8
    for m in manifest:
        case,stage=m['case'],m['stage']
        target={'eq':30000,'pull':200000}[stage]
        cp,=[r for r in checkpoints if (r['case'],r['stage'])==(case,stage)]
        assert int(cp['step'])==target==m['completed_step']==m['last_verified_step']
        assert hashlib.sha256((ROOT/cp['restart']).read_bytes()).hexdigest()==cp['sha256']==m['restart_sha256']
        samples=rows(case+'-'+stage)
        np.testing.assert_array_equal(col(samples,'step'),np.arange(0,target+1,100))
        assert all(r['case']==case and int(r['seed'])==84532 and int(float(r['N']))==CASES[case] for r in samples)
        if stage=='eq':
            continue
        assert m['frames']==101 and not m['frame_gaps']
        strain=col(samples,'strain')
        stress=col(samples,'stress_GPa')
        np.testing.assert_allclose(strain,col(samples,'Lz_A')/float(samples[0]['Lz_A'])-1,atol=1e-12,rtol=0)
        np.testing.assert_allclose(strain,col(samples,'step')*1e-6,atol=1e-12,rtol=0)
        np.testing.assert_allclose(stress,-col(samples,'Pzz_bar')/10000,atol=1e-12)
        mec,=[r for r in rows('mechanics') if r['case']==case]
        np.testing.assert_allclose([float(mec['UTS_GPa']),float(mec['UTS_strain'])],[stress.max(),strain[stress.argmax()]])
        fit=np.polyfit(strain[10:81],stress[10:81],1)
        np.testing.assert_allclose(float(mec['E_GPa']),fit[0])
        expected=set(range(0,200001,2000))
        for kind in ('ptm','dxa','mesh','twin-screen','region-stress'):
            records=rows(case+'-'+kind)
            if kind=='mesh':
                records=[r for r in records if r['probe_A']=='3.3']
            if kind=='region-stress':
                if case=='D00':
                    assert not records
                    continue
                assert len(records)==909
                np.testing.assert_allclose(col(records,'omega_A3'),float(rows('D00-eq')[-1]['volume_A3'])/CASES['D00'])
            else:
                assert len(records)==101
            assert {int(r['step']) for r in records}==expected
            for r in records:
                step=int(r['step'])
                assert r['source']==samples[step//100]['source']+f'/frame.{step}.gz'
                assert (ROOT/r['source']).is_file() and (LIVE/'panels'/case/f'{step}.npz').is_file()
        event,=[r for r in rows('events') if r['case']==case]
        assert int(event['analyzed_frames'])==101
        assert int(event['first_nonzero_DXA_step'])==min(int(r['step']) for r in rows(case+'-dxa') if float(r['total_nm'])>0)
        assert int(event['confirmation_frame'])==int(event['confirmed_twin_step'])+2000
        for step in (0,200000,int(event['confirmed_twin_step']),int(event['first_nonzero_DXA_step'])):
            for ext in ('pdf','png'):
                assert (ROOT/'figures'/f'{case}-slices-{step:06}.{ext}').stat().st_size>1000
        print(f'PASS {case} 301 NPT samples, 2001 tensile samples, 101 frames, restart hashes, fits, events and views')


if __name__=='__main__':
    main()
