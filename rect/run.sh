#!/bin/bash
set -e
export OMP_NUM_THREADS=1
h=$1
RECT_DIR=~/new_rect/earth/earth_2d_ring/rect

cd $RECT_DIR


pwd
rm -rf ../data/$h/rect
mkdir ../data/$h/rect
mkdir ../data/$h/rect/vtk
mkdir ../data/$h/rect/gnuplot
mkdir ../data/$h/rect/point_savers
rm -f ../data/$h/rect_time.txt
touch ../data/$h/rect_time.txt
{ time ~/new_rect/rect/build/rect ./earth.conf; } 2> ../data/$h/rect_time.txt
