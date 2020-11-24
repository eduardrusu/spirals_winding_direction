#################################################################################
# Cristian Eduard Rusu, 2020 August 21
# This code selects at random cutouts from DES for training and testing, and outputs
# them to a folder. For a subset of these, it also flips the cutouts along the horizontal
# axis, then outputs outputs the flipped cutouts to the same folder. All cutouts are renamed
# by cardinal number.
# The cutouts are selected amongst those without flags, and those that also have
# corresponding PS1 cutouts.
# Before running this code, run cutouts.py and utilities.py
#################################################################################

from __future__ import print_function
from PIL import Image
import pandas as pd
import numpy as np
import imageio
import os

root = "/Users/cerusu/Dropbox/Iye-san/"
rootfiles = "/Volumes/Elements/Iye-san/DES/"

# read the lists of cutouts produced by cutouts.py and utilities.py
ps1_orig = pd.read_csv(root+"ps1.lst")
ps1 = [x[0].split("_")[0] for x in ps1_orig.values.tolist()]
des_orig = pd.read_csv(root+"des.lst")
des = [x[0].split("_")[0] for x in des_orig.values.tolist()]
desoffset = pd.read_csv(root+"DES_offset.lst")
desoffset = [x[0].split("_")[0] for x in desoffset.values.tolist()]
deslargegalcomp = pd.read_csv(root+"DES_largegalcomp.lst")
deslargegalcomp = [x[0].split("_")[0] for x in deslargegalcomp.values.tolist()]
desmaskedartifact = pd.read_csv(root+"DES_maskedartifact.lst")
desmaskedartifact = [x[0].split("_")[0] for x in desmaskedartifact.values.tolist()]
desnosource = pd.read_csv(root+"DES_nosource.lst")
desnosource = [x[0].split("_")[0] for x in desnosource.values.tolist()]
ps1offset = pd.read_csv(root+"DES_offset.lst")
ps1offset = [x[0].split("_")[0] for x in ps1offset.values.tolist()]
ps1largegalcomp = pd.read_csv(root+"DES_largegalcomp.lst")
ps1largegalcomp = [x[0].split("_")[0] for x in ps1largegalcomp.values.tolist()]
ps1maskedartifact = pd.read_csv(root+"DES_maskedartifact.lst")
ps1maskedartifact = [x[0].split("_")[0] for x in ps1maskedartifact.values.tolist()]
ps1nosource = pd.read_csv(root+"DES_nosource.lst")
ps1nosource = [x[0].split("_")[0] for x in ps1nosource.values.tolist()]

# create a master sample of cutouts that exist in both DES and PS1, and contain no flags
sample = set(ps1) & set(des) - (set(desoffset) | set(deslargegalcomp) | set(desmaskedartifact)\
 | set(desnosource) | set(ps1offset) | set(ps1largegalcomp) | set(ps1maskedartifact) | set(ps1nosource))
sample = np.array(list(sample))
# reshuffle the master sample
np.random.shuffle(sample)

# the number of cutouts used for training+testing
lentraintest = 1500
# the number of cutouts used to flip the testing set
lenflipped = 500 # a subsample of traintest
traintest = sample[:lentraintest]

# create the final list of cutouts, where the numerical index in the first column denotes the
# corresponding renamed cutout.
des_orig = np.array([x[0] for x in des_orig.values.tolist() if "ell" in x[0]])
traintest_files = np.array([])
print("preparing list of cutouts..." )
for i in range(lentraintest):
    traintest_files = np.append(traintest_files,[x for x in des_orig if traintest[i] in x][0])
    if (i + 1) % 100 == 0: print("%d/%d" %(i+1,lentraintest))
ind = np.linspace(1,lentraintest,lentraintest).astype(int)
# select randomly the subsample of cutouts to flip
np.random.shuffle(ind)
ind = ind[:lenflipped]
for i in range(lenflipped):
    traintest_files = np.append(traintest_files,traintest_files[ind[i]-1][:-4] + "_flipped.png")
np.savetxt(root+"traintest_legend.lst",np.c_[np.linspace(1,lentraintest+lenflipped,\
lentraintest+lenflipped).astype(int),traintest_files],fmt="%s %s")

# create the cutouts, following the list
print("copying cutouts...")
for i in range(lentraintest+lenflipped):
    if (i + 1) % 100 == 0: print("%d/%d" %(i+1,lentraintest+lenflipped))
    if "flipped" not in traintest_files[i]:
        os.system("cp %s %s" % (rootfiles+traintest_files[i],root+"cutouts_for_classification/%d.png" %(i+1)))
    else:
        png = Image.open(rootfiles+traintest_files[i][:-12]+".png").convert("L")
        png = np.array(png)
        png = np.flip(png,0)
        imageio.imwrite(root+"cutouts_for_classification/%d.png" %(i+1), png)
