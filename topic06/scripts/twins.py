"""Cubic-symmetry Sigma3 orientation screening, followed by spatial checks."""
from itertools import permutations, product

import numpy as np


def cubic_group():
    matrices = [np.eye(3)[list(p)] * np.array(s)[:,None]
                for p in permutations(range(3)) for s in product((-1,1), repeat=3)]
    return np.array([matrix for matrix in matrices if np.linalg.det(matrix)>0])


def rotation(axis, degrees):
    x,y,z = axis/np.linalg.norm(axis)
    skew = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    angle = np.deg2rad(degrees)
    u = np.array([x,y,z])
    return np.cos(angle)*np.eye(3)+(1-np.cos(angle))*np.outer(u,u)+np.sin(angle)*skew


def quaternion_matrices(q):
    q = q/np.linalg.norm(q,axis=1)[:,None]
    x,y,z,w = q.T
    return np.stack((1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),
                     2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),
                     2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)), axis=1).reshape(-1,3,3)


def twin_screen(q, valid, offsets, shear, d2, *, export=None):
    sym = cubic_group()
    n_valid = int(valid.sum())
    remote = np.linalg.norm(offsets[valid],axis=1) > 50
    status = dict(candidate_atoms=0, BCC_checked=n_valid, status="no orientation candidates")
    if remote.sum()<20:
        return status | dict(candidate_atoms=None,status="insufficient BCC matrix reference")
    indices = np.flatnonzero(valid)
    matrices = quaternion_matrices(q[indices])
    flat_sym = sym.reshape(24,9)
    flat = matrices.reshape(n_valid,9)
    nearest = np.argmax(flat@flat_sym.T, axis=1)
    aligned = matrices@np.swapaxes(sym[nearest],1,2)
    mean = aligned[remote].mean(axis=0)
    u,_,vt = np.linalg.svd(mean)
    matrix = u@vt
    relative = matrix.T @ matrices
    flat_relative = relative.reshape(n_valid,9)
    # Every cubic equivalent of +/- 60 degrees about the four <111> axes.
    variants = np.array([rotation(np.array((1,i,j)), angle)
                         for i,j in product((-1,1),repeat=2) for angle in (-60,60)])
    thresholds = (1+2*np.cos(np.deg2rad(8)))
    candidates = np.zeros(n_valid, dtype=bool)
    for variant in variants:
        equivalent = (variant@sym).reshape(24,9)
        candidates |= np.max(flat_relative @ equivalent.T,axis=1) >= thresholds
    picked = indices[candidates]
    if export is not None:
        export(picked, relative[candidates])
    status["candidate_atoms"] = len(picked)
    if not len(picked):
        return status
    status["status"] = "orientation candidates; boundary and persistence require verification"
    if shear is not None:
        status |= dict(candidate_shear_median=np.median(shear[picked]),
                       candidate_D2_A2_median=np.median(d2[picked]))
    if len(picked)>=6:
        coords = offsets[picked]
        vals, vecs = np.linalg.eigh(np.cov(coords.T))
        hkl = set(permutations((1,1,2)))
        normals = np.array([np.array(h)*sign for h in hkl for sign in product((-1,1),repeat=3)])
        normal = matrix.T@vecs[:,0]
        compatible = np.max(abs(normals@normal))/np.sqrt(6)
        status |= dict(pooled_normal_112_misfit_deg=np.rad2deg(np.arccos(np.clip(compatible,0,1))),
                       pooled_thickness_A=np.sqrt(max(0,vals[0])))
    return status
