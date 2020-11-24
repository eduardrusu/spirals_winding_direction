#################################################################################
# Cristian Eduard Rusu, 2020 September 12
# This code takes as input a list of files containing the galaxy classifications,
# based on multiple visual classifications, of the cutouts produced by
# select_traintest.py. It outputs a PDF mosaic of pairs of DES and PS1 cutouts,
# and the associated DES classifications
#################################################################################

from __future__ import print_function
import pandas as pd
import numpy as np
from mpl_toolkits.axes_grid1 import ImageGrid
from PIL import Image
import pylab as plt
import os

cutouts = ["traintest_legend.lst"]
files = ["record_position_Edi.txt","record_position_Iye.txt","record_position_Fukumoto.txt","record_position_Tadaki.txt"]
root = "/Users/cerusu/Dropbox/Iye-san/"
files_nr = len(files)
cutouts = pd.read_csv(root+cutouts[0],header=None,delimiter=" ")
cutouts_id = np.array([x for x in cutouts[0].values.tolist()]).astype(int)
cutouts_name = np.array([x for x in cutouts[1].values.tolist()])
lengths = len(cutouts)
list_id = np.zeros([files_nr,lengths])
list_grade = np.zeros([files_nr,lengths])

for i in range(files_nr):
    lst = pd.read_csv(root+files[i],header=None,delimiter=" ")
    list_id[i] = np.array([x.split(".")[0] for x in lst[0].values.tolist()]).astype(int)
    if np.array_equal(list_id[i],cutouts_id) == False: print("ID mismatch!!!")
    list_grade[i] = np.array([x for x in lst[1].values.tolist()])
    if i != 0: lengths = np.append(lengths,len(lst))
list_id = list_id.astype(int)
list_grade = list_grade.astype(int)

if len(np.unique(lengths)) != 1: print("Input files must have same lengths!!!")
else:
    classifiers = np.array([])
    for i in range(lengths[0]):
        if len(classifiers) == 0:
            classifiers = [np.r_[np.unique(list_id.T[i]),list_grade.T[i]]]
        else:
            classifiers = np.append(classifiers,[np.r_[np.unique(list_id.T[i]),list_grade.T[i]]],axis=0)
    try: np.savetxt(root+"classifiers_DES.lst",classifiers,fmt="%d")
    except: pass

    # Create a PDF collage corresponding to disagreement_or_unclear_flipped.lst

    # read each cutout and use padding with blank images and blank text to insure a full number of columns for each row
    im1 = np.ones((128,128)) * 255 # blanck image
    rows = 14
    cols = 10
    fntsize = 20
    for i in range(len(classifiers)):
        text_1 = ""
        text_2 = ""
        for j in range(len(classifiers[i])):
            if j <= 0: string = classifiers[i][j]
            if j >= 1:
                if classifiers[i][j] == 0: string = "S"
                if classifiers[i][j] == 1: string = "Z"
                if classifiers[i][j] == 2: string = "E/I"
                if classifiers[i][j] == 3: string = "U"
            if j == 0: text_1 += "%s " % string
            if j >= 1:
                text_1 += "%s " % string
        if i == 0:
            #imrow = [np.array(Image.open(root + "cutouts_for_classification/%s.png" % classifiers[0][0]).convert("L")),\
            #np.array(Image.open(root + "cutouts_for_classification_PS1_i/%s.png" % classifiers[0][0]).convert("L"))]
            imrow = [np.array(Image.open(root + "cutouts_for_classification/%s.png" % classifiers[0][0]).convert("L")),\
            np.array(Image.open(root + "cutouts_for_classification_DES_i/%s.png" % classifiers[0][0]).convert("L"))]
            text = [text_1,text_2]
        else:
            #imrow.extend([np.array(Image.open(root + "cutouts_for_classification/%s.png" % classifiers[i][0]).convert("L")),\
            #np.array(Image.open(root + "cutouts_for_classification_PS1_i/%s.png" % classifiers[i][0]).convert("L"))])
            imrow.extend([np.array(Image.open(root + "cutouts_for_classification/%s.png" % classifiers[i][0]).convert("L")),\
            np.array(Image.open(root + "cutouts_for_classification_DES_i/%s.png" % classifiers[i][0]).convert("L"))])
            text.extend([text_1,text_2])
    if (2*len(classifiers)) % cols != 0:
        for i in range(cols - ((2*len(classifiers)) % cols)):
            imrow.extend([im1])
            text.extend([""])
    # create the image grid for each page of the PDF
    for i in range(len(text) // (rows*cols) + 1):
        print("page %d..." % (i+1))
        fig = plt.figure(figsize=(34., 45.25))
        text_ = text[i * rows*cols: (i+1) * rows*cols]
        imrow_ = imrow[i * rows*cols: (i+1) * rows*cols]
        if (len(text_)//cols) % rows == 0: grid = ImageGrid(fig,111,nrows_ncols=(rows, cols),axes_pad=0.05)
        else: grid = ImageGrid(fig,111,nrows_ncols=((len(text_)//cols) % rows, cols),axes_pad=0.05)
        j = 0
        for ax, im in zip(grid, imrow_):
            ax.imshow(im,cmap="gray",vmin=0,vmax=255)
            if np.array_equal(im,im1) == False:
                ax.annotate(text_[j],xy=(0., 120.),xytext=(0., 120.),fontsize=fntsize,color="r")
            ax.axis('off')
            j += 1
        #plt.savefig(root+"mosaic_DES_r_PS1_i_%d.pdf" % (i + 1))
        plt.savefig(root+"mosaic_DES_r_DES_i_%d.pdf" % (i + 1))
    # combine the PDFs into a single multipage PDF
    print("merging PDF...")
    text_ = ""
    for i in range(len(text) // (rows*cols) + 1):
        #text_ += "%smosaic_DES_r_PS1_i_%d.pdf " % (root,i+1)
        text_ += "%smosaic_DES_r_DES_i_%d.pdf " % (root,i+1)
    #os.system("\"/System/Library/Automator/Combine PDF Pages.action/Contents/Resources/join.py\"\
    # -o %smosaic_DES_r_PS1_i.pdf %s" % (root,text_))
    os.system("\"/System/Library/Automator/Combine PDF Pages.action/Contents/Resources/join.py\"\
     -o %smosaic_DES_r_DES_i.pdf %s" % (root,text_))
    for i in range(len(text_) // (rows*cols) + 2):
        #os.system("rm %smosaic_DES_r_PS1_i_%d.pdf" % (root,i+1))
        os.system("rm %smosaic_DES_r_DES_i_%d.pdf" % (root,i+1))
