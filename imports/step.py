"""
Reads a STEP file into one binary STL per product, in the file's own axes and in millimeters, and lists what's in it:

    imports/step.sh <file.stp> <out folder> [--error 0.1]

`parts.json` has each piece's name, faces, solids, triangles, and box, and the cylinders it has most of by area (their diameters are
the quickest check against a known size). A big single product is cut into its solids or shells, since engines often come as one.
Data only: a STEP file has no code in it.
"""
import argparse
import json
import math
import os
import re
from collections import Counter

from OCP.collections import Sequence_TDF_Label
from OCP.Bnd import Bnd_Box
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.StlAPI import StlAPI_Writer
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_SHELL, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool

args = argparse.ArgumentParser()
args.add_argument('file')
args.add_argument('out')
args.add_argument('--error', type=float, default=0.1, help='how far triangles may be from the real surface, in mm')
args.add_argument('--split', type=int, default=1500, help='cut products with more faces than this into their pieces')
args = args.parse_args()

doc = TDocStd_Document(TCollection_ExtendedString('doc'))
reader = STEPCAFControl_Reader()
reader.SetNameMode(True)
if reader.ReadFile(args.file) != IFSelect_RetDone:
    raise SystemExit(f'{args.file}: not a STEP file that can be read')
reader.Transfer(doc)
tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())


def name_of(label):
    attribute = TDataStd_Name()
    return attribute.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), attribute) else ''


def each(shape, kind, avoid=None):
    walk = TopExp_Explorer(shape, kind, avoid) if avoid is not None else TopExp_Explorer(shape, kind)
    while walk.More():
        yield walk.Current()
        walk.Next()


def leaves(label, path, place):
    if XCAFDoc_ShapeTool.IsAssembly_s(label):
        children = Sequence_TDF_Label()
        XCAFDoc_ShapeTool.GetComponents_s(label, children)
        for i in range(1, children.Length() + 1):
            child, target = children.Value(i), TDF_Label()
            XCAFDoc_ShapeTool.GetReferredShape_s(child, target)
            yield from leaves(target, path + [name_of(target) or name_of(child)], place.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(child)))
    else:
        yield path, XCAFDoc_ShapeTool.GetShape_s(label).Moved(place)


def pieces(shape):
    if sum(1 for _ in each(shape, TopAbs_FACE)) <= args.split:
        return [shape]
    out = list(each(shape, TopAbs_SOLID)) + list(each(shape, TopAbs_SHELL, TopAbs_SOLID)) + list(each(shape, TopAbs_FACE, TopAbs_SHELL))
    return out if len(out) > 1 else [shape]


os.makedirs(args.out, exist_ok=True)
found, roots = [], Sequence_TDF_Label()
tool.GetFreeShapes(roots)
for r in range(1, roots.Length() + 1):
    for path, whole in leaves(roots.Value(r), [name_of(roots.Value(r))], TopLoc_Location()):
        for k, shape in enumerate(pieces(whole)):
            BRepMesh_IncrementalMesh(shape, args.error, False, 0.35, True)
            box, bore, faces = Bnd_Box(), Counter(), 0
            BRepBndLib.Add_s(shape, box)
            for face in each(shape, TopAbs_FACE):
                faces += 1
                surface = BRepAdaptor_Surface(TopoDS.Face(face))
                if surface.GetType() == GeomAbs_Cylinder:
                    area = GProp_GProps()
                    BRepGProp.SurfaceProperties_s(face, area)
                    bore[round(surface.Cylinder().Radius() * 2, 2)] += area.Mass()
            if box.IsVoid():
                continue
            low, high = box.CornerMin(), box.CornerMax()
            low, high = [low.X(), low.Y(), low.Z()], [high.X(), high.Y(), high.Z()]
            file = f'{len(found):04d}-{re.sub("[^A-Za-z0-9]+", "-", path[-1]).strip("-") or "part"}.stl'
            writer = StlAPI_Writer()
            writer.ASCIIMode = False
            writer.Write(shape, os.path.join(args.out, file))
            size = os.path.getsize(os.path.join(args.out, file)) if os.path.exists(os.path.join(args.out, file)) else 0
            found.append({
                'file': file, 'path': path, 'piece': k, 'faces': faces, 'solids': sum(1 for _ in each(shape, TopAbs_SOLID)),
                'triangles': max(0, (size - 84) // 50), 'low': [round(v, 2) for v in low], 'high': [round(v, 2) for v in high],
                'size': [round(b - a, 2) for a, b in zip(low, high)],
                'cylinders': [[d, round(a)] for d, a in bore.most_common(8) if not math.isnan(a)],
            })
with open(os.path.join(args.out, 'parts.json'), 'w', encoding='utf8') as file:
    json.dump(found, file, indent=1, ensure_ascii=False)
print(f'{len(found)} pieces, {sum(one["triangles"] for one in found):,} triangles')
for one in sorted(found, key=lambda o: -o['faces'])[:40]:
    print(one['file'], one['faces'], 'faces', one['size'], one['cylinders'][:5])
