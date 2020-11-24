#################################################################################
# Cristian Eduard Rusu, 2020 August 30
# This code takes as input a list of files containing the galaxy classifications,
# based on multiple visual classifications, of the cutouts produced by
# select_traintest.py. It outputs the list of cutouts with classification agreement.
# For disagreeing or unclear classification it produces a companion PDF file
# containing the cutouts.
#################################################################################

from __future__ import print_function
import pandas as pd
import numpy as np
from mpl_toolkits.axes_grid1 import ImageGrid
from PIL import Image
import pylab as plt
import os

cutouts = ["traintest_legend.lst"]
#files = ["record_position_Iye.txt","record_position_Iye.txt"]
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
    agree_classifiers = np.array([])
    disagree_flipped = np.array([])
    disagree_classifiers = np.array([])
    for i in range(lengths[0]):
        if len(np.unique(list_grade.T[i])) != 1 or (len(np.unique(list_grade.T[i])) == 1 and list_grade.T[i][0] == 3):
            if len(disagree_classifiers) == 0:
                disagree_classifiers = [np.r_[np.unique(list_id.T[i]),list_grade.T[i]]]
            else:
                disagree_classifiers = np.append(disagree_classifiers,[np.r_[np.unique(list_id.T[i]),list_grade.T[i]]],axis=0)
        else:
            if len(agree_classifiers) == 0:
                agree_classifiers = [np.r_[np.unique(list_id.T[i]),list_grade.T[i][0]]]
            else:
                agree_classifiers = np.append(agree_classifiers,[np.r_[np.unique(list_id.T[i]),list_grade.T[i][0]]],axis=0)
        if "flipped" in cutouts_name[i]:
            id = np.where(cutouts == cutouts_name[i][:-12]+".png")[0][0]
            if len(np.unique(list_grade.T[i])) != 1 or len(np.unique(list_grade.T[id])) != 1 or\
             (len(np.unique(list_grade.T[i])) == 1 and len(np.unique(list_grade.T[id])) == 1 and ((list_grade.T[i][0] == 2 and\
              list_grade.T[id][0] != 2) or (list_grade.T[id][0] == 2 and list_grade.T[i][0] != 2) or (list_grade.T[id][0] == 0 and\
               list_grade.T[i][0] != 1) or (list_grade.T[id][0] == 1 and list_grade.T[i][0] != 0) or list_grade.T[id][0] == 3 or\
                list_grade.T[i][0] == 3)):
                if len(disagree_flipped) == 0:
                    disagree_flipped = [np.r_[cutouts_id[id],cutouts_id[i],list(list_grade.T[id]),list(list_grade.T[i])]]
                else:
                    disagree_flipped = np.append(disagree_flipped,[np.r_[cutouts_id[id],cutouts_id[i],list(list_grade.T[id]),\
                    list(list_grade.T[i])]],axis=0)
    try: np.savetxt(root+"agreement_classifiers.lst",agree_classifiers,fmt="%d")
    except: pass
    try: np.savetxt(root+"disagreement_or_unclear_classifiers.lst",disagree_classifiers,fmt="%d")
    except: pass
    try: np.savetxt(root+"disagreement_or_unclear_flipped.lst",disagree_flipped,fmt="%d")
    except: pass

    # Create a PDF collage corresponding to disagreement_or_unclear_classifiers.lst

    im1 = np.ones((128,128)) * 255 # blanck image
    rows = 14
    cols = 9
    fntsize = 20
    # read each cutout and use padding with blank images and blank text to insure a full number of columns for each row
    for i in range(len(disagree_classifiers)):
        text_ = ""
        for j in range(len(disagree_classifiers[i])):
            if j == 0: string = disagree_classifiers[i][j]
            if j != 0:
                if disagree_classifiers[i][j] == 0: string = "S"
                if disagree_classifiers[i][j] == 1: string = "Z"
                if disagree_classifiers[i][j] == 2: string = "E/I"
                if disagree_classifiers[i][j] == 3: string = "U"
            text_ += "%s " % string
        if i == 0:
            imrow = [np.array(Image.open(root + "cutouts_for_classification/%s.png" % disagree_classifiers[0][0]).convert("L"))]
            text = [text_]
        else:
            imrow.append(np.array(Image.open(root + "cutouts_for_classification/%s.png" % disagree_classifiers[i][0]).convert("L")))
            text.append(text_)
    if len(disagree_classifiers) % cols != 0:
        for i in range(cols - (len(disagree_classifiers) % cols)):
            imrow.append(im1)
            text.append([""])
    # create the image grid for each page of the PDF
    for i in range(len(text) // (rows*cols) + 1):
        print("page %d..." % (i+1))
        fig = plt.figure(figsize=(32., 45.25))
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
        plt.savefig(root+"mosaic_disagreement_or_unclear_classifiers_%d.pdf" % (i + 1))
    # combine the PDFs into a single multipage PDF
    print("merging PDF...")
    text_ = ""
    for i in range(len(text) // (rows*cols) + 1):
        text_ += "%smosaic_disagreement_or_unclear_classifiers_%d.pdf " % (root,i+1)
    os.system("\"/System/Library/Automator/Combine PDF Pages.action/Contents/Resources/join.py\"\
     -o %smosaic_disagreement_or_unclear_classifiers.pdf %s" % (root,text_))
    for i in range(len(text_) // (rows*cols) + 2):
        os.system("rm %smosaic_disagreement_or_unclear_classifiers_%d.pdf" % (root,i+1))

    # Create a PDF collage corresponding to disagreement_or_unclear_flipped.lst

    # read each cutout and use padding with blank images and blank text to insure a full number of columns for each row
    cols = 10
    for i in range(len(disagree_flipped)):
        text_1 = ""
        text_2 = ""
        for j in range(len(disagree_flipped[i])):
            if j <= 1: string = disagree_flipped[i][j]
            if j >= 2:
                if disagree_flipped[i][j] == 0: string = "S"
                if disagree_flipped[i][j] == 1: string = "Z"
                if disagree_flipped[i][j] == 2: string = "E/I"
                if disagree_flipped[i][j] == 3: string = "U"
            if j == 0: text_1 += "%s " % string
            if j == 1: text_2 += "%s " % string
            if j >= 2:
                if j - 1 <= (len(disagree_flipped[i]) - 2)/2: text_1 += "%s " % string
                if j - 1 > (len(disagree_flipped[i]) - 2)/2: text_2 += "%s " % string
        if i == 0:
            imrow = [np.array(Image.open(root + "cutouts_for_classification/%s.png" % disagree_flipped[0][0]).convert("L")),\
            np.array(Image.open(root + "cutouts_for_classification/%s.png" % disagree_flipped[0][1]).convert("L"))]
            text = [text_1,text_2]
        else:
            imrow.extend([np.array(Image.open(root + "cutouts_for_classification/%s.png" % disagree_flipped[i][0]).convert("L")),\
            np.array(Image.open(root + "cutouts_for_classification/%s.png" % disagree_flipped[i][1]).convert("L"))])
            text.extend([text_1,text_2])
    if (2*len(disagree_flipped)) % cols != 0:
        for i in range(cols - ((2*len(disagree_flipped)) % cols)):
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
        plt.savefig(root+"mosaic_disagreement_or_unclear_flipped_%d.pdf" % (i + 1))
    # combine the PDFs into a single multipage PDF
    print("merging PDF...")
    text_ = ""
    for i in range(len(text) // (rows*cols) + 1):
        text_ += "%smosaic_disagreement_or_unclear_flipped_%d.pdf " % (root,i+1)
    os.system("\"/System/Library/Automator/Combine PDF Pages.action/Contents/Resources/join.py\"\
     -o %smosaic_disagreement_or_unclear_flipped.pdf %s" % (root,text_))
    for i in range(len(text_) // (rows*cols) + 2):
        os.system("rm %smosaic_disagreement_or_unclear_flipped_%d.pdf" % (root,i+1))

    # Create a PDF collage for each classifier for the objects where only that classifier disagrees with the rest

    disagree_single_classifier = np.ones(len(disagree_classifiers)) * -1
    for i in range(len(disagree_classifiers)):
        x = disagree_classifiers.T[1:].T[i]
        if len(np.unique(x)) == 2 and set([len(np.where(x==np.unique(x)[0])[0]),len(np.where(x==np.unique(x)[1])[0])]) == {1,3}:
            for j in range(len(files)):
                if len(np.where(x==x[j])[0]) == 1: disagree_single_classifier[i] = j
    for k in range(len(files)):
        disagree_classifiers_ = disagree_classifiers[np.where(disagree_single_classifier == k)]
        # read each cutout and use padding with blank images and blank text to insure a full number of columns for each row
        cols = 9
        for i in range(len(disagree_classifiers_)):
            text_ = ""
            for j in range(len(disagree_classifiers_[i])):
                if j == 0: string = disagree_classifiers_[i][j]
                if j != 0:
                    if disagree_classifiers_[i][j] == 0: string = "S"
                    if disagree_classifiers_[i][j] == 1: string = "Z"
                    if disagree_classifiers_[i][j] == 2: string = "E/I"
                    if disagree_classifiers_[i][j] == 3: string = "U"
                text_ += "%s " % string
            if i == 0:
                imrow = [np.array(Image.open(root + "cutouts_for_classification/%s.png" % disagree_classifiers_[0][0]).convert("L"))]
                text = [text_]
            else:
                imrow.append(np.array(Image.open(root + "cutouts_for_classification/%s.png" % disagree_classifiers_[i][0]).convert("L")))
                text.append(text_)
        if len(disagree_classifiers_) % cols != 0:
            for i in range(cols - (len(disagree_classifiers_) % cols)):
                imrow.append(im1)
                text.append([""])
        # create the image grid for each page of the PDF
        for i in range(len(text) // (rows*cols) + 1):
            print("page %d..." % (i+1))
            fig = plt.figure(figsize=(32., 45.25))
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
            plt.savefig(root+"mosaic_disagreement_single_classifier_%d_%d.pdf" % (k,i+1))
        # combine the PDFs into a single multipage PDF
        print("merging PDF...")
        text_ = ""
        for i in range(len(text) // (rows*cols) + 1):
            text_ += "%smosaic_disagreement_single_classifier_%d_%d.pdf " % (root,k,i+1)
        os.system("\"/System/Library/Automator/Combine PDF Pages.action/Contents/Resources/join.py\"\
     -o %smosaic_disagreement_single_classifier_%d.pdf %s" % (root,k,text_))
        for i in range(len(text_) // (rows*cols) + 2):
            os.system("rm %smosaic_disagreement_single_classifier_%d_%d.pdf" % (root,k,i+1))
