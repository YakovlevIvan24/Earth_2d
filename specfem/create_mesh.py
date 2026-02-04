import gmsh
import math

def create_circular_quad_mesh_simple(max_size:int):
    gmsh.initialize()
    gmsh.model.add("circle_quad_mesh")
    
    # Parameters
    R = 25000
    center_tag = 1  # Explicit tag for center
    
    # Create points
    center = gmsh.model.geo.addPoint(0, 0, 0)  # tag 1
    p1 = gmsh.model.geo.addPoint(R, 0, 0)      # tag 2
    p2 = gmsh.model.geo.addPoint(0, R, 0)      # tag 3
    p3 = gmsh.model.geo.addPoint(-R, 0, 0)     # tag 4
    p4 = gmsh.model.geo.addPoint(0, -R, 0)     # tag 5
    
    # Create circle arcs (all oriented the same way)
    circle1 = gmsh.model.geo.addCircleArc(p1, center, p2)  # 1st quadrant
    circle2 = gmsh.model.geo.addCircleArc(p2, center, p3)  # 2nd quadrant  
    circle3 = gmsh.model.geo.addCircleArc(p3, center, p4)  # 3rd quadrant
    circle4 = gmsh.model.geo.addCircleArc(p4, center, p1)  # 4th quadrant
    
    # Create curve loop (all arcs should be oriented consistently)
    curve_loop = gmsh.model.geo.addCurveLoop([circle1, circle2, circle3, circle4])

    # Create surface
    surface = gmsh.model.geo.addPlaneSurface([curve_loop])
    
    gmsh.model.geo.synchronize()
    
    # Add physical groups
    gmsh.model.addPhysicalGroup(1, [circle1, circle2, circle3, circle4], 
                               name="Top")
    gmsh.model.addPhysicalGroup(2, [surface], name="M0")
    
    # Quad mesh settings
    gmsh.option.setNumber("Mesh.RecombineAll", 1)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.Algorithm", 8)
    
    # Mesh size
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", max_size // 2)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", max_size)
    
    # Generate mesh
    gmsh.model.mesh.generate(2)
    
    # Save
    gmsh.write("specfem/MESH/circle_on_rect.msh")
    print("Circular mesh with quadrilateral elements created!")
    
    gmsh.fltk.run()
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

