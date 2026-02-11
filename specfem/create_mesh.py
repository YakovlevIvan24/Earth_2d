import gmsh
import math

def create_circular_quad_mesh_simple(h):
    gmsh.initialize()
    gmsh.model.add("disk_square_core")

    R = 25000
    R_in = 10000
    a = R_in
    c = gmsh.model.geo.addPoint(0, 0, 0)

    s1 = gmsh.model.geo.addPoint(a,  a, 0)
    s2 = gmsh.model.geo.addPoint(-a,  a, 0)
    s3 = gmsh.model.geo.addPoint(-a, -a, 0)
    s4 = gmsh.model.geo.addPoint(a, -a, 0)

    l12 = gmsh.model.geo.addLine(s1, s2)
    l23 = gmsh.model.geo.addLine(s2, s3)
    l34 = gmsh.model.geo.addLine(s3, s4)
    l41 = gmsh.model.geo.addLine(s4, s1)

    cl_sq = gmsh.model.geo.addCurveLoop([l12, l23, l34, l41])
    surf_sq = gmsh.model.geo.addPlaneSurface([cl_sq])

    pc = R / math.sqrt(2)
    o1 = gmsh.model.geo.addPoint(pc, pc, 0)
    o2 = gmsh.model.geo.addPoint(-pc,  pc, 0)
    o3 = gmsh.model.geo.addPoint(-pc, -pc, 0)
    o4 = gmsh.model.geo.addPoint(pc, -pc, 0)

    a12 = gmsh.model.geo.addCircleArc(o1, c, o2)
    a23 = gmsh.model.geo.addCircleArc(o2, c, o3)
    a34 = gmsh.model.geo.addCircleArc(o3, c, o4)
    a41 = gmsh.model.geo.addCircleArc(o4, c, o1)

    r1 = gmsh.model.geo.addLine(s1, o1)
    r2 = gmsh.model.geo.addLine(s2, o2)
    r3 = gmsh.model.geo.addLine(s3, o3)
    r4 = gmsh.model.geo.addLine(s4, o4)

    cl1 = gmsh.model.geo.addCurveLoop([ r1, a12, -r2, -l12 ])
    cl2 = gmsh.model.geo.addCurveLoop([ r2, a23, -r3, -l23 ])
    cl3 = gmsh.model.geo.addCurveLoop([ r3, a34, -r4, -l34 ])
    cl4 = gmsh.model.geo.addCurveLoop([ r4, a41, -r1, -l41 ])

    s1o = gmsh.model.geo.addPlaneSurface([cl1])
    s2o = gmsh.model.geo.addPlaneSurface([cl2])
    s3o = gmsh.model.geo.addPlaneSurface([cl3])
    s4o = gmsh.model.geo.addPlaneSurface([cl4])

    gmsh.model.geo.synchronize()

    n_core = int((2*a)/h)
    n_rad  = int((R-R_in)/h)
    n_arc  = int((math.pi*R/2)/h)

    for l in [l12, l23, l34, l41]:
        gmsh.model.mesh.setTransfiniteCurve(l, n_core + 1)

    for r in [r1, r2, r3, r4]:
        gmsh.model.mesh.setTransfiniteCurve(r, n_rad + 1)

    for a in [a12, a23, a34, a41]:
        gmsh.model.mesh.setTransfiniteCurve(a, n_core + 1)

    gmsh.model.mesh.setTransfiniteSurface(surf_sq)
    for s in [s1o, s2o, s3o, s4o]:
        gmsh.model.mesh.setTransfiniteSurface(s)

    gmsh.model.mesh.setRecombine(2, surf_sq)
    for s in [s1o, s2o, s3o, s4o]:
        gmsh.model.mesh.setRecombine(2, s)

    gmsh.option.setNumber("Mesh.ElementOrder", 1)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", h//2)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", h)

    gmsh.model.addPhysicalGroup(1, [a12, a23, a34, a41], name="Top")
    gmsh.model.addPhysicalGroup(2, [surf_sq, s1o, s2o, s3o, s4o], name="M0")

    gmsh.model.mesh.generate(2)
    gmsh.write("specfem/MESH/circle_on_rect.msh")

    # gmsh.fltk.run()
    gmsh.finalize()


# create_circular_quad_mesh_simple(300)




# import gmsh
# import math

# def create_circular_quad_mesh_transfinite(h):
#     gmsh.initialize()
#     gmsh.model.add("circle_quad_transfinite")

#     R = 25000

#     # -------- Points --------
#     c  = gmsh.model.geo.addPoint(0, 0, 0)
#     p1 = gmsh.model.geo.addPoint(R, 0, 0)
#     p2 = gmsh.model.geo.addPoint(0, R, 0)
#     p3 = gmsh.model.geo.addPoint(-R, 0, 0)
#     p4 = gmsh.model.geo.addPoint(0, -R, 0)

#     # -------- Circle arcs (CCW) --------
#     a12 = gmsh.model.geo.addCircleArc(p1, c, p2)
#     a23 = gmsh.model.geo.addCircleArc(p2, c, p3)
#     a34 = gmsh.model.geo.addCircleArc(p3, c, p4)
#     a41 = gmsh.model.geo.addCircleArc(p4, c, p1)

#     # -------- Radial lines (center → boundary) --------
#     l1 = gmsh.model.geo.addLine(c, p1)
#     l2 = gmsh.model.geo.addLine(c, p2)
#     l3 = gmsh.model.geo.addLine(c, p3)
#     l4 = gmsh.model.geo.addLine(c, p4)

#     # -------- Curve loops (STRICT CCW) --------
#     cl1 = gmsh.model.geo.addCurveLoop([ l1,  a12, -l2 ])
#     cl2 = gmsh.model.geo.addCurveLoop([ l2,  a23, -l3 ])
#     cl3 = gmsh.model.geo.addCurveLoop([ l3,  a34, -l4 ])
#     cl4 = gmsh.model.geo.addCurveLoop([ l4,  a41, -l1 ])

#     s1 = gmsh.model.geo.addPlaneSurface([cl1])
#     s2 = gmsh.model.geo.addPlaneSurface([cl2])
#     s3 = gmsh.model.geo.addPlaneSurface([cl3])
#     s4 = gmsh.model.geo.addPlaneSurface([cl4])

#     gmsh.model.geo.synchronize()

#     # -------- Transfinite control --------
#     n_radial = int(R / h)
#     n_arc    = int((math.pi * R / 2) / h)

#     for l in [l1, l2, l3, l4]:
#         gmsh.model.mesh.setTransfiniteCurve(l, n_radial + 1)

#     for a in [a12, a23, a34, a41]:
#         gmsh.model.mesh.setTransfiniteCurve(a, n_arc + 1)

#     for s in [s1, s2, s3, s4]:
#         gmsh.model.mesh.setTransfiniteSurface(s)
#         gmsh.model.mesh.setRecombine(2, s)

#     # -------- Mesh options --------
#     gmsh.option.setNumber("Mesh.RecombineAll", 1)
#     gmsh.option.setNumber("Mesh.ElementOrder", 1)  # MUST for SPECFEM
#     gmsh.option.setNumber("Mesh.Algorithm", 8)

#     # -------- Physical groups --------
#     gmsh.model.addPhysicalGroup(1, [a12, a23, a34, a41], name="Boundary")
#     gmsh.model.addPhysicalGroup(2, [s1, s2, s3, s4], name="M0")

#     # -------- Generate --------
#     gmsh.model.mesh.generate(2)
#     gmsh.write("circle_transfinite_ok.msh")

#     gmsh.fltk.run()
#     gmsh.finalize()

