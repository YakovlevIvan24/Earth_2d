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
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", 20)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", max_size)
    
    # Generate mesh
    gmsh.model.mesh.generate(2)
    
    # Save
    gmsh.write("./specfem/MESH/circle_on_rect.msh")
    print("Circular mesh with quadrilateral elements created!")
    
    # gmsh.fltk.run()
    gmsh.finalize()

# create_circular_quad_mesh_simple()




# import gmsh
# import math

# def create_specfem_mesh():
#     gmsh.initialize()
#     gmsh.model.add("specfem_circle")
    
#     R = 25000
#     num_points = 60
    
#     # Create circle points
#     circle_points = []
#     for i in range(num_points):
#         theta = 2 * math.pi * i / num_points
#         x = R * math.cos(theta)
#         y = R * math.sin(theta)
#         tag = gmsh.model.geo.addPoint(x, y, 0)
#         circle_points.append(tag)
    
#     # Create circle curve
#     circle_curve = gmsh.model.geo.addSpline(circle_points + [circle_points[0]])
    
#     # Create surface
#     curve_loop = gmsh.model.geo.addCurveLoop([circle_curve])
#     surface = gmsh.model.geo.addPlaneSurface([curve_loop])
    
#     gmsh.model.geo.synchronize()
    
#     # SPECFEM2D physical groups - FREE SURFACE
#     gmsh.model.addPhysicalGroup(1, [circle_curve], name="free_surface")  # free surface boundary
#     gmsh.model.addPhysicalGroup(2, [surface], name="elastic")  # elastic domain
    
#     # Use triangles for SPECFEM2D
#     gmsh.option.setNumber("Mesh.RecombineAll", 0)  # Triangles
    
#     # Set mesh size
#     gmsh.option.setNumber("Mesh.CharacteristicLengthMin", 500)
#     gmsh.option.setNumber("Mesh.CharacteristicLengthMax", 1000)
    
#     # Generate mesh
#     gmsh.model.mesh.generate(2)
    
#      gmsh.fltk.run()
#     gmsh.write("specfem_mesh.msh")
#     print("SPECFEM2D mesh with free surface created!")
#     gmsh.finalize()

# create_specfem_mesh()
