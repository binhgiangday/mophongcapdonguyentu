"""Compare a dense replay against the primary branch before locating DXA onset."""
import argparse
import numpy as np
from ovito.io import import_file
from ovito.modifiers import DislocationAnalysisModifier as DXA
from series import LIVE, DATA, CASES, ROWS, save_csv, stages


def compare(primary, replay):
    a = import_file(str(primary)).compute()
    b = import_file(str(replay)).compute()
    np.testing.assert_array_equal(a.particles.identifiers,b.particles.identifiers)
    cell_error = np.abs(a.cell[...] - b.cell[...]).max()
    return np.abs(np.asarray(a.particles.positions)-np.asarray(b.particles.positions)).max(), cell_error


def main(case, start, end):
    directory = LIVE/"replays"/case/f"{start}-{end}"
    primary, frames = stages(case,"pull")
    raw = ROWS.findall((directory/"md.log").read_text())[-1]
    values = np.array([line.split() for line in raw.splitlines()], float)
    np.testing.assert_array_equal(values[:,0],np.arange(start,end+1,100))
    checks=[]
    for row in values:
        step=int(row[0])
        source=primary[step][0]
        assert source[1]==row[1]
        np.testing.assert_allclose(row[13],step*1e-6,atol=1e-10,rtol=0)
        frame=directory/f"frame.{step}.gz"
        dx, dc = compare(frames[step],frame) if step in frames else (None, None)
        checks.append(dict(case=case,step=step,stress_GPa=row[14],
                           abs_stress_error_GPa=abs(row[14]-source[14]),
                           abs_temp_error_K=abs(row[2]-source[2]), max_position_error_A=dx,
                           max_cell_error_A=dc))
    basename=DATA/f"{case}-replay-{start}-{end}"
    save_csv(basename.with_suffix(".csv"),checks,list(checks[0]))
    matched=all(r["abs_stress_error_GPa"]<1e-7 and r["abs_temp_error_K"]<1e-5 and
                (r["max_position_error_A"] or 0)<1e-6 and
                (r["max_cell_error_A"] or 0)<=1e-8 for r in checks)
    print("Replay agrees within tolerance:",matched,flush=True)
    rows=[]
    for record in checks:
        step=record["step"]
        pipeline=import_file(str(directory/f"frame.{step}.gz"))
        pipeline.modifiers.append(DXA(input_crystal_structure=DXA.Lattice.BCC))
        data=pipeline.compute()
        assert data.attributes["Timestep"]==step and data.particles.count==primary[step][0][1]
        lines=data.dislocations.lines
        half=[line for line in lines if np.allclose(np.abs(line.true_burgers_vector),.5)]
        closed=sum(line.is_loop and not line.is_infinite_line for line in half)
        rows.append(dict(case=case,seed=84532,step=step,matched=matched,
                         lines=len(lines),total_nm=sum(line.length for line in lines)/10,
                         half111_nm=sum(line.length for line in half)/10,loops111=closed))
        save_csv(DATA/f"{basename.name}-dxa.csv",rows,list(rows[0]))
        print(step,len(lines),closed,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case",choices=CASES)
    parser.add_argument("start",type=int)
    parser.add_argument("end",type=int)
    args=parser.parse_args()
    main(args.case,args.start,args.end)
