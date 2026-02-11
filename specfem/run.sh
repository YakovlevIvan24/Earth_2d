#!/bin/bash
#
# script runs mesher and solver (in serial)
# using this example setup
#

set -e

h=$1


SPECFEM_DIR=~/new_rect/earth/earth_2d_ring/specfem

cd $SPECFEM_DIR

rm -rf ../data/$h/specfem
mkdir ../data/$h/specfem


echo "running example: `date`"
currentdir=`pwd`

# sets up directory structure in current example directoy

mkdir -p OUTPUT_FILES

# cleans output files
rm -rf OUTPUT_FILES/*

cd $currentdir

# links executables
mkdir -p bin
cd bin/
rm -f xmeshfem2D xspecfem2D
ln -s ~/specfem2d/bin/xmeshfem2D
ln -s ~/specfem2d/bin/xspecfem2D
cd ../




# Mesh generation
# python3 create_mesh.py
cd ./MESH
rm ./LibGmsh2Specfem_convert_Gmsh_to_Specfem2D_official.py
ln -s ~/specfem2d/utils/Gmsh/LibGmsh2Specfem_convert_Gmsh_to_Specfem2D_official.py
python3 ./LibGmsh2Specfem_convert_Gmsh_to_Specfem2D_official.py circle_on_rect.msh -t F
cd ../
# stores setup
cp DATA/Par_file OUTPUT_FILES/
cp DATA/SOURCE OUTPUT_FILES/

# Get the number of processors
NPROC=`grep ^NPROC DATA/Par_file | cut -d = -f 2 | cut -d \# -f 1 | tr -d ' '`

# runs database generation
if [ "$NPROC" -eq 1 ]; then
  # This is a serial simulation
  echo
  echo "running mesher..."
  echo
  ./bin/xmeshfem2D
else
  # This is a MPI simulation
  echo
  echo "running mesher on $NPROC processors..."
  echo
  mpirun -np $NPROC ./bin/xmeshfem2D
fi
# checks exit code
if [[ $? -ne 0 ]]; then exit 1; fi


rm -f ../data/$h/specfem_time.txt
touch ../data/$h/specfem_time.txt


# runs simulation
if [ "$NPROC" -eq 1 ]; then
  # This is a serial simulation
  echo
  echo "running solver..."
  echo
  { time ./bin/xspecfem2D; } 2> ../data/$h/specfem_time.txt 
else
  # This is a MPI simulation
  echo
  echo "running solver on $NPROC processors..."
  echo
  mpirun -np $NPROC ./bin/xspecfem2D
fi
# checks exit code
if [[ $? -ne 0 ]]; then exit 1; fi

# stores output
cp DATA/*SOURCE* DATA/*STATIONS* OUTPUT_FILES


echo Обработка данных
cd ./DATA
python3 combine_specfem_data.py
mv specfem* ../../data/$h/specfem
cd ../
mv MESH/circle_on_rect.msh ../data/$h/specfem/circle_on_rect.msh
if [[ $? -ne 0 ]]; then exit 1; fi

echo
echo "see results in directory: OUTPUT_FILES/"
echo
echo "done"
echo `date`
