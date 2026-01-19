set -e

python configure-cyl2_2d.py

rm -rf result
mkdir result
mkdir result/vtk
mkdir result/gnuplot
mkdir result/point_savers
direction=1 interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/cyl2_2d_center_cyl2_2d_external.cfg | tee output-run.txt
direction=3 interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/cyl2_2d_center_cyl2_2d_external.cfg | tee -a output-run.txt

interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/from_cyl2_2d_external_to_cyl2_2d_R_8_receivers.cfg | tee -a output-run.txt

interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/from_cyl2_2d_external_to_cyl2_2d_R_8_receivers_radial.cfg | tee -a output-run.txt

python post-interpolation.py

time ~/new_rect/rect/build/rect ./cyl2_2d.conf | tee -a output-run.txt
