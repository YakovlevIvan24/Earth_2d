#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=1
h=$1
RECT_DIR=~/new_rect/earth/earth_2d_ring/rect

cd $RECT_DIR

python create_conf.py



rm -rf ../data/topo/$h
mkdir ../data/topo/$h
mkdir ../data/topo/$h/rect
mkdir ../data/topo/$h/rect/vtk
mkdir ../data/topo/$h/rect/gnuplot
mkdir ../data/topo/$h/rect/point_savers
rm -f ../data/topo/$h/rect_time.txt
touch ../data/topo/$h/rect_time.txt

direction=1 interpolation=curve2curve ~/new_rect/rect/build/interpolation ./interpolation_cfg/center_external.cfg | tee output-run.txt
direction=3 interpolation=curve2curve ~/new_rect/rect/build/interpolation ./interpolation_cfg/center_external.cfg | tee -a output-run.txt


direction=1 interpolation=curve2curve ~/new_rect/rect/build/interpolation ./interpolation_cfg/external_patch.cfg | tee output-run.txt
direction=2 interpolation=curve2curve ~/new_rect/rect/build/interpolation ./interpolation_cfg/external_patch.cfg | tee -a output-run.txt



# interpolation=barycentric ~/new_rect/rect/build/interpolation ./interpolation_cfg/from_external_to_receivers_B.cfg | tee -a output-run.txt

interpolation=curve2curve ~/new_rect/rect/build/interpolation ./interpolation_cfg/from_external_to_receivers_A.cfg | tee -a output-run.txt
interpolation=curve2curve ~/new_rect/rect/build/interpolation ./interpolation_cfg/from_patch_to_receivers_A.cfg | tee -a output-run.txt

~/new_rect/rect/build/contact_finder core_contact.cfg

{ time ~/new_rect/rect/build/rect ./earth_no_patch.conf; } 2> ../data/topo/$h/rect_no_patch_time.txt

{ time ~/new_rect/rect/build/rect ./earth_no_tr.conf; } 2> ../data/topo/$h/rect_no_tr_time.txt

{ time ~/new_rect/rect/build/rect ./earth.conf; } 2> ../data/topo/$h/rect_time.txt