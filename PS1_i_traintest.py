#################################################################################
# Cristian Eduard Rusu, 2020 September 12
# This code creates a folder with PS1 i-band counterparts for the files created by
# select_traintest.py
#################################################################################

from __future__ import print_function
from PIL import Image
import pandas as pd
import numpy as np
import imageio
import os

root = "/Users/cerusu/Dropbox/Iye-san/"
#rootfiles = "/Volumes/Elements/Iye-san/PS1_i/"
rootfiles = "/Volumes/Elements/Iye-san/DES_i/"

# read the lists of files in PS1_i/ as well as those produced by select_traintest.py
#ps1_orig = pd.read_csv(root+"ps1_i.lst",header=None)
ps1_orig = pd.read_csv(root+"des_i.lst",header=None)
ps1 = [x[0] for x in ps1_orig.values.tolist() if "ell" in x[0]]
ps1_name = np.array([x[0].split("_")[0] for x in ps1_orig.values.tolist() if "ell" in x[0]])
traintest_orig = pd.read_csv(root+"traintest_legend.lst",header=None,delimiter=" ")
traintest_id = list(traintest_orig[0])
traintest_name = list(traintest_orig[1])

# match the two lists and write the corresponding PS1 i-band list
ps1_matched = []
for i in range(len(traintest_name)):
    name = traintest_name[i].split("_")[0]
    if "flipped" not in traintest_name[i]:
        try: ps1_matched.append(ps1[np.where(ps1_name == name)[0][0]])
        except:
            print("match missing!")
            ps1_matched.append("none") # in case the file does not exist
    else:
        try: ps1_matched.append(ps1[np.where(ps1_name == name)[0][0]][:-4]+"_flipped.png")
        except:
            print("match missing!")
            ps1_matched.append("none")
#np.savetxt(root+"traintest_legend_PS1_i.lst",np.c_[traintest_id,ps1_matched],fmt="%s %s")
np.savetxt(root+"traintest_legend_DES_i.lst",np.c_[traintest_id,ps1_matched],fmt="%s %s")

# create the cutouts, following the list
print("copying cutouts...")
im1 = np.ones((128,128)) * 255 # blanck image
for i in range(len(traintest_name)):
    if (i + 1) % 100 == 0: print("%d/%d" %(i+1,len(traintest_name)))
    if "flipped" not in ps1_matched[i] and ps1_matched[i] != "none":
        #os.system("cp %s %s" % (rootfiles+ps1_matched[i],root+"cutouts_for_classification_PS1_i/%d.png" %(i+1)))
        os.system("cp %s %s" % (rootfiles+ps1_matched[i],root+"cutouts_for_classification_DES_i/%d.png" %(i+1)))
    if "flipped" in ps1_matched[i]:
        png = Image.open(rootfiles+ps1_matched[i][:-12]+".png").convert("L")
        png = np.array(png)
        png = np.flip(png,0)
        #imageio.imwrite(root+"cutouts_for_classification_PS1_i/%d.png" %(i+1), png)
        imageio.imwrite(root+"cutouts_for_classification_DES_i/%d.png" %(i+1), png)
    if ps1_matched[i] == "none":
        imageio.imwrite(root+"cutouts_for_classification_DES_i/%d.png" %(i+1), im1)
