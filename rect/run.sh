#!/bin/bash
set -e
export OMP_NUM_THREADS=1
h=$1
RECT_DIR=~/new_rect/earth/earth_2d_ring/rect

cd $RECT_DIR

python configure-cyl2_2d.py


pwd
rm -rf ../data/$h/rect
mkdir ../data/$h/rect
mkdir ../data/$h/rect/vtk
mkdir ../data/$h/rect/gnuplot
mkdir ../data/$h/rect/point_savers
rm -f ../data/$h/rect_time.txt
touch ../data/$h/rect_time.txt

direction=1 interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/cyl2_2d_center_cyl2_2d_external.cfg | tee output-run.txt
direction=3 interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/cyl2_2d_center_cyl2_2d_external.cfg | tee -a output-run.txt

interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/from_cyl2_2d_external_to_cyl2_2d_R_8_receivers.cfg | tee -a output-run.txt

interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/from_cyl2_2d_external_to_cyl2_2d_R_8_receivers_radial.cfg | tee -a output-run.txt

python post-interpolation.py

{ time ~/new_rect/rect/build/rect ./cyl2_2d.conf; } 2> ../data/$h/rect_time.txt

bash plot.sh $h