#!/usr/bin/env python3
"""Expand the xacro and print the mass budget / CoG (cad_origin frame).
   ros2 run dangpo_description check_model.py   (or python3 tools/check_model.py <path/to/dangpo.urdf.xacro>)"""
import subprocess, sys, os
import xml.etree.ElementTree as ET
import numpy as np


def rpy_mat(r, p, y):
    cr, sr, cp, sp, cy, sy = np.cos(r), np.sin(r), np.cos(p), np.sin(p), np.cos(y), np.sin(y)
    return np.array([[cy*cp, cy*sp*sr-sy*cr, cy*sp*cr+sy*sr], [sy*cp, sy*sp*sr+cy*cr, sy*sp*cr-cy*sr], [-sp, cp*sr, cp*cr]])


def origin(el):
    o = el.find('origin') if el is not None else None
    xyz = np.array([float(v) for v in (o.get('xyz', '0 0 0') if o is not None else '0 0 0').split()])
    rpy = [float(v) for v in (o.get('rpy', '0 0 0') if o is not None else '0 0 0').split()]
    T = np.eye(4); T[:3, :3] = rpy_mat(*rpy); T[:3, 3] = xyz
    return T


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        from ament_index_python.packages import get_package_share_directory
        path = os.path.join(get_package_share_directory('dangpo_description'), 'urdf', 'dangpo.urdf.xacro')
    root = ET.fromstring(subprocess.check_output(['xacro', path, 'gazebo:=false']))
    parent = {j.find('child').get('link'): (j.find('parent').get('link'), origin(j)) for j in root.findall('joint')}

    def T_world(link):
        T = np.eye(4)
        while link in parent:
            p, Tj = parent[link]; T = Tj @ T; link = p
        return T
    T_cad = np.linalg.inv(T_world('cad_origin'))
    M = 0; S = np.zeros(3)
    print(f"{'link':26s} {'mass kg':>8s}   CoG in cad_origin [mm]")
    for l in root.findall('link'):
        i = l.find('inertial')
        if i is None:
            continue
        m = float(i.find('mass').get('value'))
        c = (T_cad @ T_world(l.get('name')) @ origin(i))[:3, 3]
        M += m; S += m * c
        print(f"{l.get('name'):26s} {m:8.3f}   ({c[0]*1e3:7.1f}, {c[1]*1e3:6.1f}, {c[2]*1e3:6.1f})")
    C = S / M
    print(f"\nTOTAL {M:.2f} kg   CoG ({C[0]*1e3:.1f}, {C[1]*1e3:.1f}, {C[2]*1e3:.1f}) mm in cad_origin")
    print(f"rated load of the purchased hull 210 kg -> payload now {M-20.0:.1f} kg ({(M-20.0)/210*100:.0f} % of 210)")


if __name__ == '__main__':
    main()
