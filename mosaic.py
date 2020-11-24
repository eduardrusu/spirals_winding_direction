#################################################################################
# Cristian Eduard Rusu, 2020 August 21
# The user can use this code to produce a multi-page PDF mosaic of the downloaded PS1, DES
# and DSS cutouts. The mosaic uses color cutouts, gray-scale cutouts, as well as
# the best-fit Sersic fits and their residuals.
#################################################################################

import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1 import ImageGrid
import numpy as np
from PIL import Image
import pandas
import glob
import os

root = "/Users/cerusu/Dropbox/Iye-san/CUTOUTS/"
os.chdir(root)
list = pandas.read_excel("/Users/cerusu/Dropbox/Iye-san/leda20200109A.xlsx")
list = list[:500]
id = list['objname'].values.tolist()
logr25 = np.array(list['logr25 (log of axis ratio (major axis/minor axis))'].values.tolist())
ell = 1 - 1/(10**logr25)
ell[np.isnan(ell) == True] = np.mean(ell[np.isnan(ell) == False])
im1 = np.ones((128,128)) * 255 # blanck image
rows = 14
fntsizex = 22
fntsizey = 18

record_ell_PS1 = np.ones(len(list)) * 100
record_ell_DES = np.ones(len(list)) * 100
record_ell_DSS = np.ones(len(list)) * 100

for k in range(len(list)):
    PS1color = glob.glob(id[k] + "*PS1.jpg")
    DEScolor = glob.glob(id[k] + "*DES.jpg")
    PS1msk = glob.glob(id[k] + "*ell*PS1*.png")
    PS1resid = glob.glob(id[k] + "*PS1_resid.png")
    DESmsk = glob.glob(id[k] + "*ell*DES*.png")
    DESresid = glob.glob(id[k] + "*DES_resid.png")
    DSSmsk = glob.glob(id[k] + "*ell*DSS*.png")
    DSSresid = glob.glob(id[k] + "*DSS_resid.png")

    if len(PS1color) != 0: im_PS1color = np.array(Image.open(root + PS1color[0]).convert("RGB"))
    else: im_PS1color = im1
    if len(DEScolor) != 0: im_DEScolor = np.array(Image.open(root + DEScolor[0]).convert("RGB"))
    else: im_DEScolor = im1
    if len(PS1msk) != 0: im_PS1msk = np.array(Image.open(root + PS1msk[0]).convert("L"))
    else: im_PS1msk = im1
    if len(PS1resid) != 0: im_PS1resid = np.array(Image.open(root + PS1resid[0]).convert("L"))
    else: im_PS1resid = im1
    if len(DESmsk) != 0: im_DESmsk = np.array(Image.open(root + DESmsk[0]).convert("L"))
    else: im_DESmsk = im1
    if len(DESresid) != 0: im_DESresid = np.array(Image.open(root + DESresid[0]).convert("L"))
    else: im_DESresid = im1
    if len(DSSmsk) != 0: im_DSSmsk = np.array(Image.open(root + DSSmsk[0]).convert("L"))
    else: im_DSSmsk = im1
    if len(DSSresid) != 0: im_DSSresid = np.array(Image.open(root + DSSresid[0]).convert("L"))
    else: im_DSSresid = im1

    imrow_ = [im1,im_PS1color,im_DEScolor,im_PS1msk,im_PS1resid,im_DESmsk,im_DESresid,im_DSSmsk,im_DSSresid]
    if k % rows == 0: imrow = imrow_
    else: imrow.extend(imrow_)

    err_artifact = "artifact: "
    err_comp = "gal comp: "
    err_offset = "offset: "
    err_segmentation = "no source: "
    lst = [PS1msk,DESmsk,DSSmsk]
    for i in range(len(lst)):
        try:
            if "maskedartifact" in lst[i][0]:
                if "_PS1" in lst[i][0]: err_artifact += "PS1,"
                if "_DES" in lst[i][0]: err_artifact += "DES,"
                if "_DSS" in lst[i][0]: err_artifact += "DSS,"
        except: pass
        try:
            if "largegalcomp" in lst[i][0]:
                if "_PS1" in lst[i][0]: err_comp += "PS1,"
                if "_DES" in lst[i][0]: err_comp += "DES,"
                if "_DSS" in lst[i][0]: err_comp += "DSS,"
        except: pass
        try:
            if "offset" in lst[i][0]:
                if "_PS1" in lst[i][0]: err_offset += "PS1,"
                if "_DES" in lst[i][0]: err_offset += "DES,"
                if "_DSS" in lst[i][0]: err_offset += "DSS,"
        except: pass
        try:
            if "nosource" in lst[i][0]:
                if "_PS1" in lst[i][0]: err_segmentation += "PS1,"
                if "_DES" in lst[i][0]: err_segmentation += "DES,"
                if "_DSS" in lst[i][0]: err_segmentation += "DSS,"
        except: pass
    if err_artifact == "artifact: " and err_comp == "gal comp: " and err_offset == "offset: " and err_segmentation == "no source: ":
        text = ""
    else:
        if err_artifact == "artifact: " and err_comp == "gal comp: " and err_offset != "offset: " and err_segmentation == "no source: ":
            text = err_offset + "\n"
        if err_artifact == "artifact: " and err_comp != "gal comp: " and err_offset == "offset: " and err_segmentation == "no source: ":
            text = err_comp + "\n"
        if err_artifact != "artifact: " and err_comp == "gal comp: " and err_offset == "offset: " and err_segmentation == "no source: ":
            text = err_artifact + "\n"
        if err_artifact == "artifact: " and err_comp != "gal comp: " and err_offset != "offset: " and err_segmentation == "no source: ":
            text = err_comp + "\n" + err_offset + "\n"
        if err_artifact != "artifact: " and err_comp == "gal comp: " and err_offset != "offset: " and err_segmentation == "no source: ":
            text = err_artifact + "\n" + err_offset + "\n"
        if err_artifact != "artifact: " and err_comp != "gal comp: " and err_offset == "offset: " and err_segmentation == "no source: ":
            text = err_artifact + "\n" + err_comp + "\n"
        if err_artifact == "artifact: " and err_comp == "gal comp: " and err_offset == "offset: " and err_segmentation != "no source: ":
            text = err_segmentation + "\n"
        if err_artifact == "artifact: " and err_comp == "gal comp: " and err_offset != "offset: " and err_segmentation != "no source: ":
            text = err_offset + "\n" + err_segmentation + "\n"
        if err_artifact == "artifact: " and err_comp != "gal comp: " and err_offset == "offset: " and err_segmentation != "no source: ":
            text = err_comp + "\n" + err_segmentation + "\n"
        if err_artifact != "artifact: " and err_comp == "gal comp: " and err_offset == "offset: " and err_segmentation != "no source: ":
            text = err_artifact + "\n" + err_segmentation + "\n"
        if err_artifact == "artifact: " and err_comp != "gal comp: " and err_offset != "offset: " and err_segmentation != "no source: ":
            text = err_comp + "\n" + err_offset + "\n" + err_segmentation + "\n"
        if err_artifact != "artifact: " and err_comp == "gal comp: " and err_offset != "offset: " and err_segmentation != "no source: ":
            text = err_artifact + "\n" + err_offset + "\n" + err_segmentation + "\n"
        if err_artifact != "artifact: " and err_comp != "gal comp: " and err_offset == "offset: " and err_segmentation != "no source: ":
            text = err_artifact + "\n" + err_comp + "\n" + err_segmentation + "\n"

    ell_PS1 = ''
    ell_DES = ''
    ell_DSS = ''
    try:
        ell_PS1 = "%.2f" % float(PS1msk[0].split('_')[1][3:])
        record_ell_PS1[k] = float("%.2f" % float(PS1msk[0].split('_')[1][3:]))
    except: ell_PS1 = "-"
    try:
        ell_DES = "%.2f" % float(DESmsk[0].split('_')[1][3:])
        record_ell_DES[k] = float("%.2f" % float(DESmsk[0].split('_')[1][3:]))
    except: ell_DES = "-"
    try:
        ell_DSS = "%.2f" % float(DSSmsk[0].split('_')[1][3:])
        record_ell_DSS[k] = float("%.2f" % float(DSSmsk[0].split('_')[1][3:]))
    except: ell_DSS = "-"

    textrow_ = "%s\n" % id[k] + "leda ell %.2f\n" % ell[k] + "PS1 ell %s\n" % ell_PS1 \
+ "DES ell %s\n" % ell_DES + "DSS ell %s\n" % ell_DSS + text
    if k % rows == 0: textrow = [textrow_]
    else: textrow.extend([textrow_])

    if (k+1) % rows == 0 or k+1 == len(list):
        print("page %d..." % (k // rows + 1))
        fig = plt.figure(figsize=(32., 45.25))
        if (k+1) % rows == 0: grid = ImageGrid(fig,111,nrows_ncols=(rows, 9),axes_pad=0.05)
        else: grid = ImageGrid(fig,111,nrows_ncols=((k+1) % rows, 9),axes_pad=0.05)
        i = 0
        for ax, im in zip(grid, imrow):
            i += 1
            if i % 9 == 1: ax.annotate(textrow[i // 9],xy=(0., 120.),xytext=(0., 120.),fontsize=fntsizey)
            if i == 1: ax.set_title('description',fontsize=fntsizex)
            if i == 2: ax.set_title('PS1 color',fontsize=fntsizex)
            if i == 3: ax.set_title('DES color',fontsize=fntsizex)
            if i == 4: ax.set_title('PS1 r-band\n companions\n masked',fontsize=fntsizex)
            if i == 5: ax.set_title('PS1 r-band\n segmentation\n residuals',fontsize=fntsizex)
            if i == 6: ax.set_title('DES r-band\n companions\n masked',fontsize=fntsizex)
            if i == 7: ax.set_title('DES r-band\n segmentation\n residuals',fontsize=fntsizex)
            if i == 8: ax.set_title('DSS r-band\n companions\n masked',fontsize=fntsizex)
            if i == 9: ax.set_title('DSS r-band\n segmentation\n residuals',fontsize=fntsizex)
            if (i % 9 == 2 or i % 9 == 3) and np.min(im) < 255: ax.imshow(im)
            else: ax.imshow(im,cmap="gray",vmin=0,vmax=255)
            ax.axis('off')
        plt.savefig("/Users/cerusu/Dropbox/Iye-san/mosaic%d.pdf" % (k // rows + 1))
root = "/Users/cerusu/Dropbox/Iye-san/"
os.chdir(root)
text = ""
for i in range(k // rows + 1):
    text += "%smosaic%d.pdf " % (root,i+1)
os.system("\"/System/Library/Automator/Combine PDF Pages.action/Contents/Resources/join.py\" -o %smosaic.pdf %s"\
 % (root,text))
for i in range(k // rows + 1):
    os.system("rm %smosaic%d.pdf" % (root,i+1))
