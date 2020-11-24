#!/usr/bin/env python

#################################################################################
# Cristian Eduard Rusu, 2020 August 21

# Contains code from:
# https://ps1images.stsci.edu/ps1image.html
# https://datalab.noao.edu/desdr1/analysis/DwarfGalaxyDESDR1_20171101.ipynb

# This code downloads cutouts (either color in gri-bands, or gray-scale in r-band) from
# DSS, DES or PS1, for given coordinates contained in the master file leda20200109B.xlsx.
# For each cutout, it fits a Sersic profile to the central galaxy and masks nearby objects.
# Finally, it writes the cutouts to disk, including in log-stretch format to enhance galaxy
# struture, and attaches several possible flags to the cutout name.
#################################################################################

from __future__ import print_function
import time
start = time.time()
import numpy as np
from astropy.table import Table
from PIL import Image
import os
from astropy.io import fits
import imageio
import pandas
from scipy import ndimage
from scipy import stats
import requests
from io import BytesIO
from astroquery.skyview import SkyView
from pyvo.dal import sia
from astropy import io,utils
from photutils import detect_threshold
from astropy.convolution import Gaussian2DKernel
from astropy.stats import gaussian_fwhm_to_sigma
from photutils import detect_sources
from scipy.ndimage import gaussian_filter
from astropy.modeling.models import Sersic2D
from scipy.optimize import minimize
import glob

#os.chdir("/Users/cerusu/Dropbox/Iye-san/PS1")
print("Processing input table...")

root = "/Volumes/Elements/Iye-san/"
#root = "/Users/cerusu/Dropbox/Iye-san/"
list = pandas.read_excel(root + "leda20200109B.xlsx")
list = list[:45000] # 136199 for the whole file
# test for name duplicates:
#id = list['objname'].values.tolist()
#print(len(id) == len(set(id))) # True
id = list['objname'].values.tolist()
ra = np.array(list['ra2000'].values.tolist())
dec = np.array(list['de2000'].values.tolist())
magB = np.array(list['bt (B-mag)'].values.tolist())
logd25 = np.array(list['logd25 (log of apparent diameter (d25 in 0.1 arcmin)) (unit=log(0.1 arcmin))'].values.tolist())

#len(magB[np.isnan(magB)==True]) # 2070
#len(np.isnan(logd25)[np.isnan(logd25)==True]) # 5247
# fix missing logd25 based on mag scaling:
for i in range(len(list)):
    if (np.isnan(magB[i]) == False) and (np.isnan(logd25[i]) == True):
        logd25[i] = np.median(logd25[(magB < magB[i] + 0.05) & (magB > magB[i] - 0.05) & (np.isnan(logd25) == False)])
        #print(magB[i],np.median(logd25[(magB < magB[i] + 0.05) & (magB > magB[i] - 0.05) & (np.isnan(logd25) == False)]))
logd25[np.isnan(logd25) == True] = np.median(logd25[np.isnan(logd25) == False])
diameter = 60 * 0.1 * 10**(logd25) # arcsec
print("---%s seconds ---" % (time.time()-start))

scalePS1 = 0.25 # arcsec/pixel
scaleDSS = 1.00
scaleDES = 0.263

survey = "PS1" # use the lines below for a different survey
#survey = "DSS"
#survey = "DES"
if survey == "PS1": scale = scalePS1
if survey == "DSS": scale = scaleDSS
if survey == "DES":
    scale = scaleDES
    # set up Simple Image Access (SIA) service
    DEF_ACCESS_URL = "https://datalab.noao.edu/sia/des_dr1"
    svc = sia.SIAService(DEF_ACCESS_URL)

def getimages(ra,dec,size=240,filters="grizy"):

    """Query ps1filenames.py service to get a list of images

    ra, dec = position in degrees
    size = image size in pixels (0.25 arcsec/pixel)
    filters = string with filters to include
    Returns a table with the results
    """

    service = "https://ps1images.stsci.edu/cgi-bin/ps1filenames.py"
    url = ("{service}?ra={ra}&dec={dec}&size={size}&format=fits"
           "&filters={filters}").format(**locals())
    table = Table.read(url, format='ascii')
    return table

def geturl(ra, dec, size=240, output_size=None, filters="grizy", format="jpg", color=False):

    """Get URL for images in the table

    ra, dec = position in degrees
    size = extracted image size in pixels (0.25 arcsec/pixel)
    output_size = output (display) image size in pixels (default = size).
                  output_size has no effect for fits format images.
    filters = string with filters to include
    format = data format (options are "jpg", "png" or "fits")
    color = if True, creates a color image (only for jpg or png format).
            Default is return a list of URLs for single-filter grayscale images.
    Returns a string with the URL
    """

    if color and format == "fits":
        raise ValueError("color images are available only for jpg or png formats")
    if format not in ("jpg","png","fits"):
        raise ValueError("format must be one of jpg, png, fits")
    table = getimages(ra,dec,size=size,filters=filters)
    url = ("https://ps1images.stsci.edu/cgi-bin/fitscut.cgi?"
           "ra={ra}&dec={dec}&size={size}&format={format}").format(**locals())
    if output_size:
        url = url + "&output_size={}".format(output_size)
    # sort filters from red to blue
    flist = ["yzirg".find(x) for x in table['filter']]
    table = table[np.argsort(flist)]
    if color:
        if len(table) > 3:
            # pick 3 filters
            table = table[[0,len(table)//2,len(table)-1]]
        for i, param in enumerate(["red","green","blue"]):
            url = url + "&{}={}".format(param,table['filename'][i])
    else:
        urlbase = url + "&red="
        url = []
        for filename in table['filename']:
            url.append(urlbase+filename)
    return url

def getcolorim(ra, dec, size=240, output_size=None, filters="grizy", format="jpg"):

    """Get color image at a sky position

    ra, dec = position in degrees
    size = extracted image size in pixels (0.25 arcsec/pixel)
    output_size = output (display) image size in pixels (default = size).
                  output_size has no effect for fits format images.
    filters = string with filters to include
    format = data format (options are "jpg", "png")
    Returns the image
    """

    if format not in ("jpg","png"):
        raise ValueError("format must be jpg or png")
    url = geturl(ra,dec,size=size,filters=filters,output_size=output_size,format=format,color=True)
    r = requests.get(url)
    im = Image.open(BytesIO(r.content))
    return im

def logstretch(img,a=1000):
    img = np.log10(a*img+1)/np.log10(a+1)
    # https://docs.astropy.org/en/stable/api/astropy.visualization.LogStretch.html
    return img

def download_deepest_images(ra,dec,fov=0.1,bands=['r']):
    imgTable = svc.search((ra,dec), (fov/np.cos(dec*np.pi/180), fov), verbosity=2).to_table() #.votable #.get_first_table()
    #print("The full image list contains {:d} entries.".format(len(imgTable)))

    sel0 = (imgTable['proctype'] == b'Stack') & (imgTable['prodtype']==b'image') # basic selection
    images = []
    for band in bands:
        #print("Band {:s}: ".format(band), end='')
        sel = sel0 & (imgTable['obs_bandpass'] == band.encode()) # add 'band' to selection
        Table = imgTable[sel] # select
        row = Table[np.argmax(Table['exptime'].data.data.astype('float'))] # pick image with longest exposure time
        url = row['access_url'] # get the download URL
        #print('downloading deepest stacked image...')
        img = io.fits.getdata(utils.data.download_file(url.decode(),cache=True,show_progress=False,timeout=120))
        # .decode() b/c in Python 3 url is of "byte" type and getdata() expects "string" type
        images.append(img)

    print("Downloaded {:d} images.".format(len(images)))
    return images

def mask(data,threshold_=2.,sigma_=3.,size_=3,npixels_=4):
    '''Used to create segmentation map'''
    threshold = detect_threshold(data,threshold_)
    sigma = sigma_ * gaussian_fwhm_to_sigma
    kernel = Gaussian2DKernel(sigma, x_size=size_, y_size=size_)
    kernel.normalize()
    segm = detect_sources(data, threshold, npixels=npixels_, filter_kernel=kernel)
    return np.array(segm)

def convertint(data):
    min = np.min(data)
    max = np.max(data)
    data = (data - min)/(max - min) * 255
    #data = np.int16(data)
    data = np.uint8(data)
    return data

def fitting(imgdata,segmdata,val,err_offset,main=True):
    '''Fits a Sersic profile to the cutout'''
    filtered = gaussian_filter(imgdata, sigma=5)
    segm_single = np.copy(segmdata)
    segm_single[segm_single != val] = 0
    segm_single[segm_single == val] = 1
    filtered = filtered * segm_single
    peak = np.max(filtered)
    centerx = np.where(filtered == peak)[1][0]
    centery = np.where(filtered == peak)[0][0]
    #print(centerx, centery)
    if (np.sqrt((cutoutsize/2-centerx)**2+(cutoutsize/2-centery)**2) > cutoutsize/10) and main == True:
        err_offset = "_offset"
    amplitude = np.max(imgdata[segm_single == 1]) * 0.2 # empirical scaling factor,
    # since amplitude = Surface brightness at r_eff
    #print(amplitude)
    r_eff = 0.5 * np.mean([np.max(np.where(segm_single == 1)[1]) - np.min(np.where(segm_single == 1)[1])\
                            ,np.max(np.where(segm_single == 1)[0]) - np.min(np.where(segm_single == 1)[0])])
    #print(r_eff)
    x,y = np.meshgrid(np.arange(cutoutsize), np.arange(cutoutsize))
    data = np.copy(imgdata)
    data = data * segm_single
    noise = np.sqrt(data)
    noise[noise==0] = np.unique(np.sort(np.sqrt(data)))[1]
    def chi2(arg):
        amplitude,r_eff,n,x_0,y_0,ellip,theta = arg
        #print(amplitude,r_eff,n,x_0,y_0,ellip,theta)
        model = Sersic2D(amplitude, r_eff, n, x_0, y_0, ellip, theta)(x,y)
        return np.sum((data - model)**2/noise**2)
    optimal = minimize(chi2, np.array([amplitude, r_eff, 1, centerx, centery, .5, -1],dtype=object),\
    method='Nelder-Mead',options={'maxiter': 1000})
    model = Sersic2D(optimal.x[0],optimal.x[1],optimal.x[2],optimal.x[3],optimal.x[4],optimal.x[5],optimal.x[6])(x,y)
    #print(optimal.x[0],optimal.x[1],optimal.x[2],optimal.x[3],optimal.x[4],optimal.x[5],optimal.x[6])
    resid = data - model
    msk = np.copy(imgdata)
    msk[segm_single == 1] = 0
    return optimal.x[5],data,model,resid,msk,err_offset

existing = glob.glob(root + "ORIGINALS_i/*.npy")
cutoutsize = 128.0
color = False
timestep = np.array([])
#for i in range(500):
for i in range(len(list)):
  # if the data has not been previously downloaded; this is because, for reasons unclear, this code misses some
  # cutouts on first run, so the user my want to run it more than once
  if root + "ORIGINALS_i/" + id[i] + "_" + survey + ".npy" in existing: print(id[i] + "_" + survey + ".npy exists")
  else:
    start1 = time.time()
    size = int(1.3 * diameter[i] / scale) # scale each cutout to be 30% larger than the diameter of the galaxy it contains
    err_offset = ""
    err_majorcompanion = ""
    err_maskedartifact = ""
    err_segmentation = ""
    minorcomp = []
    if color == False:
        if survey == "PS1":
            try: # because this will fail if the coordinates are not inside the survey, or if the data is corrupted
                fitsurl = geturl(ra[i], dec[i], size=size, filters="i", format="fits")
                img = fits.open(fitsurl[0])
                # test for significant number of blank pixels
                if float(len(img[0].data[img[0].data==0]))/len(np.ndarray.flatten(img[0].data)) > 0.05: err_maskedartifact = "_maskedartifact"
                # if the returned cutout is not square, fix it with zero pixel padding if the missing region is small
                lenx = np.shape(img[0].data)[0]; leny = np.shape(img[0].data)[1]
                if (float(abs(lenx - leny))/np.max([lenx,leny]) < 0.2) and (float(len(img[0].data[img[0].data==0]))/len(np.ndarray.flatten(img[0].data)) < 0.5):
                    if lenx != leny:
                        board = np.zeros((np.max([lenx,leny]),np.max([lenx,leny])))
                        if lenx > leny: board[:,lenx-leny:] = img[0].data
                        else: board[leny-lenx:,:] = img[0].data
                        img[0].data = board

                    img[0].data[np.isnan(img[0].data) == True] = 0
                    corr = cutoutsize / (np.shape(img[0].data)[0]*cutoutsize/size)
                    # since the cutout size depends on the size of the galaxy, rescale it to a standard number of pixels
                    img[0].data = ndimage.zoom(img[0].data.astype(int), corr*cutoutsize/size, order=3)
                    img[0].data = np.flip(img[0].data,0)
                    np.save(root + "ORIGINALS_i/" + id[i] + "_" + survey + ".npy", img[0].data, allow_pickle=True)
                    # unless I use astype(int), I need to use lower order

                    #from astropy.stats import sigma_clip
                    #msk = sigma_clip(img[0].data[img[0].data < 0],sigma_lower=3,sigma_upper=None)
                    #max = np.max(img[0].data[img[0].data < 0][msk.mask == True])
                    #img[0].data[img[0].data <= max] = 0
                    # detect sources inside the cutout
                    try: segm1 = mask(img[0].data,threshold_=10.,sigma_=5.,size_=5,npixels_=16); segm1 = convertint(segm1)
                    except: pass
                    try: segm2 = mask(img[0].data,threshold_=6.,sigma_=5.,size_=5,npixels_=16); segm2 = convertint(segm2)
                    except: err_segmentation = "_nosource"
                    if err_segmentation == "":
                        try:
                            if len(np.unique(segm1)) > len(np.unique(segm2)): segm = segm1
                            else: segm = segm2
                        except: segm = segm2
                        val = segm[int(cutoutsize/2)][int(cutoutsize/2)]
                        if val != 0:
                            ellgal,data,model,resid,msk,err_offset = fitting(img[0].data,segm,val,err_offset,True)
                            # uncomment these lines to produce cutouts of the best-fit model, segmentation map and residuals
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_model.png", model)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_segm.png", np.uint8(segm))
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_resid.png", resid)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + survey + "_data.png", data)
                            sizegal = len(segm[segm == val])
                            for j in range(len(np.unique(segm))):
                                val = np.sort(np.unique(segm))[j]
                                if j != 0 and val != segm[int(cutoutsize/2)][int(cutoutsize/2)]:
                                    ell,data,model,resid,msk,err_offset = fitting(img[0].data,segm,val,err_offset,False)
                                    if (ell <= 0.1 and ell >= -0.1) or (len(segm[segm == val]) <= 2.0/3 * sizegal):
                                        minorcomp.append(val)
                                    if (ell > 0.1 or ell < -0.1) and len(segm[segm == val]) > 2.0/3 * sizegal:
                                        err_majorcompanion = "_largegalcomp"
                        else:
                            err_offset = "_offset"
                            segmmax = 0
                            for j in range(len(np.unique(segm))):
                                val = np.sort(np.unique(segm))[j]
                                if j != 0:
                                    ell,data,model,resid,msk,err_offset = fitting(img[0].data,segm,val,err_offset,False)
                                    if len(segm[segm == val]) > segmmax:
                                        ellgal,datagal,modelgal,residgal,mskgal,err_offsetgal = ell,data,model,resid,msk,err_offset
                                        segmmax = len(segm[segm == val])
                            # uncomment these lines to produce cutouts of the best-fit model, segmentation map and residuals
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_model.png", modelgal)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_segm.png", np.uint8(segm))
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_resid.png", residgal)

                    # mask nearby objects and apply log-scaling
                    imgorig = np.copy(img[0].data)
                    for j in range(len(minorcomp)):
                        img[0].data[segm == minorcomp[j]] = 0
                    img[0].data[img[0].data <= 0] = 0
                    img[0].data += 1000
                    img[0].data = logstretch(img[0].data,1000)
                    img[0].data = convertint(img[0].data)
                    #img.writeto(root + "PS1/" + id[i] + "_PS1.fits", overwrite = True)

                    # write the files appending flags to the file name
                    err = err_offset + err_majorcompanion + err_maskedartifact + err_segmentation
                    if err_segmentation == "":
                        imageio.imwrite(root + "PS1_i/" + id[i] + "_ell%.2f_" % ellgal + survey + "%s.png" %err, img[0].data)
                    else:
                        imageio.imwrite(root + "PS1_i/" + id[i] + "_ell_" + survey + "%s.png" %err, img[0].data)

                    # also save the cutout without masking nearby objects
                    imgorig[imgorig <= 0] = 0
                    imgorig += 1000
                    imgorig = logstretch(imgorig,1000)
                    imgorig = convertint(imgorig)
                    imageio.imwrite(root + "PS1_i/" + id[i] + "_" + survey + ".png", imgorig)
                else: print("Survey footprint trimmed")
            except: print("%s not in %s" % (id[i],survey))
        if survey == "DSS":
            try:
                fitsurl = SkyView.get_image_list(position='%s %s' %(ra[i],dec[i]),survey='DSS2 Red',coordinates="J2000",pixels=size,scaling="Linear")
                img = fits.open(fitsurl[0])
                if float(len(img[0].data[img[0].data==0]))/len(np.ndarray.flatten(img[0].data)) > 0.05: err_maskedartifact = "_maskedartifact"
                lenx = np.shape(img[0].data)[0]; leny = np.shape(img[0].data)[1]
                if (float(abs(lenx - leny))/np.max([lenx,leny]) < 0.2) and (float(len(img[0].data[img[0].data==0]))/len(np.ndarray.flatten(img[0].data)) < 0.5):
                    if lenx != leny:
                        board = np.zeros((np.max([lenx,leny]),np.max([lenx,leny])))
                        if lenx > leny: board[:,lenx-leny:] = img[0].data
                        else: board[leny-lenx:,:] = img[0].data
                        img[0].data = board

                    img[0].data[np.isnan(img[0].data) == True] = 0
                    img[0].data = np.flip(img[0].data,0)
                    corr = cutoutsize / (np.shape(img[0].data)[0]*cutoutsize/size)
                    img[0].data = ndimage.zoom(img[0].data.astype(int), corr*cutoutsize/size, order=3)
                    sky = stats.mode(np.ndarray.flatten(img[0].data))[0][0]
                    img[0].data -= sky
                    np.save(root + "ORIGINALS_i/" + id[i] + "_" + survey + ".npy", img[0].data, allow_pickle=True)
                    # unless I use astype(int) I need to use lower order

                    #from astropy.stats import sigma_clip
                    #msk = sigma_clip(img[0].data[img[0].data < 0],sigma_lower=3,sigma_upper=None)
                    #max = np.max(img[0].data[img[0].data < 0][msk.mask == True])
                    #img[0].data[img[0].data <= max] = 0

                    try: segm1 = mask(img[0].data,threshold_=10.,sigma_=5.,size_=5,npixels_=16); segm1 = convertint(segm1)
                    except: pass
                    try: segm2 = mask(img[0].data,threshold_=6.,sigma_=5.,size_=5,npixels_=16); segm2 = convertint(segm2)
                    except: err_segmentation = "_nosource"
                    if err_segmentation == "":
                        try:
                            if len(np.unique(segm1)) > len(np.unique(segm2)): segm = segm1
                            else: segm = segm2
                        except: segm = segm2
                        val = segm[int(cutoutsize/2)][int(cutoutsize/2)]
                        if val != 0:
                            ellgal,data,model,resid,msk,err_offset = fitting(img[0].data,segm,val,err_offset,True)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_model.png", model)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_segm.png", np.uint8(segm))
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_resid.png", resid)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + survey + "_data.png", data)
                            sizegal = len(segm[segm == val])
                            for j in range(len(np.unique(segm))):
                                val = np.sort(np.unique(segm))[j]
                                if j != 0 and val != segm[int(cutoutsize/2)][int(cutoutsize/2)]:
                                    ell,data,model,resid,msk,err_offset = fitting(img[0].data,segm,val,err_offset,False)
                                    if (ell <= 0.1 and ell >= -0.1) or (len(segm[segm == val]) <= 2.0/3 * sizegal):
                                        minorcomp.append(val)
                                    if (ell > 0.1 or ell < -0.1) and len(segm[segm == val]) > 2.0/3 * sizegal:
                                        err_majorcompanion = "_largegalcomp"
                        else:
                            err_offset = "_offset"
                            segmmax = 0
                            for j in range(len(np.unique(segm))):
                                val = np.sort(np.unique(segm))[j]
                                if j != 0:
                                    ell,data,model,resid,msk,err_offset = fitting(img[0].data,segm,val,err_offset,False)
                                    if len(segm[segm == val]) > segmmax:
                                        ellgal,datagal,modelgal,residgal,mskgal,err_offsetgal = ell,data,model,resid,msk,err_offset
                                        segmmax = len(segm[segm == val])
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_model.png", modelgal)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_segm.png", np.uint8(segm))
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_resid.png", residgal)

                    imgorig = np.copy(img[0].data)
                    for j in range(len(minorcomp)):
                        img[0].data[segm == minorcomp[j]] = 0
                    img[0].data[img[0].data <= 0] = 0
                    img[0].data += 1000
                    img[0].data = logstretch(img[0].data,1000)
                    img[0].data = convertint(img[0].data)
                    #img.writeto(root + "PS1/" + id[i] + "_PS1.fits", overwrite = True)

                    err = err_offset + err_majorcompanion + err_maskedartifact + err_segmentation
                    if err_segmentation == "":
                        imageio.imwrite(root + "DSS/" + id[i] + "_ell%.2f_" % ellgal + survey + "%s.png" %err, img[0].data)
                    else:
                        imageio.imwrite(root + "DSS/" + id[i] + "_ell_" + survey + "%s.png" %err, img[0].data)

                    imgorig[imgorig <= 0] = 0
                    imgorig += 1000
                    imgorig = logstretch(imgorig,1000)
                    imgorig = convertint(imgorig)
                    imageio.imwrite(root + "DSS/" + id[i] + "_" + survey + ".png", imgorig)
                else: print("Survey footprint trimmed")
            except: print("%s not in %s" % (id[i],survey))
        if survey == "DES":
            try:
                img = download_deepest_images(ra[i],dec[i],fov=size*scale/3600,bands=['i'])
                if float(len(img[0][img[0]==0]))/len(np.ndarray.flatten(img[0])) > 0.05: err_maskedartifact = "_maskedartifact"
                lenx = np.shape(img[0])[0]; leny = np.shape(img[0])[1]
                if (float(abs(lenx - leny))/np.max([lenx,leny]) < 0.2) and (float(len(img[0][img[0]==0]))/len(np.ndarray.flatten(img[0])) < 0.5):
                    if lenx != leny:
                        board = np.zeros((np.max([lenx,leny]),np.max([lenx,leny])))
                        if lenx > leny: board[:,lenx-leny:] = img[0]
                        else: board[leny-lenx:,:] = img[0]
                        img[0] = board

                    img[0][np.isnan(img[0]) == True] = 0
                    corr = cutoutsize / (np.shape(img[0])[0]*cutoutsize/size)
                    img = ndimage.zoom(img[0].astype(int), corr*cutoutsize/size, order=3)
                    img = np.flip(img,0)
                    img = np.flip(img,1)
                    np.save(root + "ORIGINALS_i/" + id[i] + "_" + survey + ".npy", img, allow_pickle=True)

                    try: segm1 = mask(img,threshold_=10.,sigma_=5.,size_=5,npixels_=16); segm1 = convertint(segm1)
                    except: pass
                    try: segm2 = mask(img,threshold_=6.,sigma_=5.,size_=5,npixels_=16); segm2 = convertint(segm2)
                    except: err_segmentation = "_nosource"
                    if err_segmentation == "":
                        try:
                            if len(np.unique(segm1)) > len(np.unique(segm2)): segm = segm1
                            else: segm = segm2
                        except: segm = segm2
                        val = segm[int(cutoutsize/2)][int(cutoutsize/2)]
                        if val != 0:
                            ellgal,data,model,resid,msk,err_offset = fitting(img,segm,val,err_offset,True)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_model.png", model)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_segm.png", np.uint8(segm))
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_resid.png", resid)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + survey + "_data.png", data)
                            sizegal = len(segm[segm == val])
                            for j in range(len(np.unique(segm))):
                                val = np.sort(np.unique(segm))[j]
                                if j != 0 and val != segm[int(cutoutsize/2)][int(cutoutsize/2)]:
                                    ell,data,model,resid,msk,err_offset = fitting(img,segm,val,err_offset,False)
                                    if (ell <= 0.1 and ell >= -0.1) or (len(segm[segm == val]) <= 2.0/3 * sizegal):
                                        minorcomp.append(val)
                                    if (ell > 0.1 or ell < -0.1) and len(segm[segm == val]) > 2.0/3 * sizegal:
                                        err_majorcompanion = "_largegalcomp"
                        else:
                            err_offset = "_offset"
                            segmmax = 0
                            for j in range(len(np.unique(segm))):
                                val = np.sort(np.unique(segm))[j]
                                if j != 0:
                                    ell,data,model,resid,msk,err_offset = fitting(img,segm,val,err_offset,False)
                                    if len(segm[segm == val]) > segmmax:
                                        ellgal,datagal,modelgal,residgal,mskgal,err_offsetgal = ell,data,model,resid,msk,err_offset
                                        segmmax = len(segm[segm == val])
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_model.png", modelgal)
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_segm.png", np.uint8(segm))
                            #imageio.imwrite(root + "CUTOUTS/" + id[i] + "_" + survey + "_resid.png", residgal)

                    imgorig = np.copy(img)
                    for j in range(len(minorcomp)):
                        img[segm == minorcomp[j]] = 0
                    img[img <= 0] = 0
                    img += 50
                    img = logstretch(img,1000)
                    img = convertint(img)
                    #img.writeto(root + "PS1/" + id[i] + "_PS1.fits", overwrite = True)

                    err = err_offset + err_majorcompanion + err_maskedartifact + err_segmentation
                    if err_segmentation == "":
                        imageio.imwrite(root + "DES_i/" + id[i] + "_ell%.2f_" % ellgal + survey + "%s.png" %err, img)
                    else:
                        imageio.imwrite(root + "DES_i/" + id[i] + "_ell_" + survey + "%s.png" %err, img)

                    imgorig[imgorig <= 0] = 0
                    imgorig += 50
                    imgorig = logstretch(imgorig,1000)
                    imgorig = convertint(imgorig)
                    imageio.imwrite(root + "DES_i/" + id[i] + "_" + survey + ".png", imgorig)
                else: print("Survey footprint trimmed or masked")
            except: print("%s not in %s" % (id[i],survey))
    if color == True:
        # produce color cutouts for PS1 or DES
        if survey == "PS1":
            try:
                img = getcolorim(ra[i], dec[i], size=size, filters="gri", format="jpg")
                r,g,b = img.split()
                corr = cutoutsize / (np.shape(np.array(r))[0]*cutoutsize/size)
                r = ndimage.zoom(np.array(r), corr*cutoutsize/size, order=3)
                g = ndimage.zoom(np.array(g), corr*cutoutsize/size, order=3)
                b = ndimage.zoom(np.array(b), corr*cutoutsize/size, order=3)
                r = Image.fromarray(r,mode=None)
                g = Image.fromarray(g,mode=None)
                b = Image.fromarray(b,mode=None)
                img = Image.merge('RGB', (r,g,b))
                img.save(root + "CUTOUTS/" + id[i] + "_PS1.jpg")
            except: print("%s not in PS1" % id[i])
        if survey == "DES":
            try:
                img = download_deepest_images(ra[i],dec[i],fov=size*scale/3600,bands=['g','r','i'])
                img[0] = np.flip(img[0],0); img[0] = np.flip(img[0],1)
                img[1] = np.flip(img[1],0); img[1] = np.flip(img[1],1)
                img[2] = np.flip(img[2],0); img[2] = np.flip(img[2],1)
                r = img[2]
                g = img[1]
                b = img[0]
                if np.shape(r) == np.shape(g) and np.shape(g) == np.shape(b):
                    r = ndimage.zoom(r.astype(int), cutoutsize/size, order=3)
                    b = ndimage.zoom(b.astype(int), cutoutsize/size, order=3)
                    g = ndimage.zoom(g.astype(int), cutoutsize/size, order=3)
                    r[r <= 0] = 0; r += 50; r = logstretch(r,1000)
                    g[g <= 0] = 0; g += 50; g = logstretch(g,1000)
                    b[b <= 0] = 0; b += 50; b = logstretch(b,1000)
                    min = np.min([r,g,b]); max = np.max([r,g,b])
                    r = (r - min)/(max - min) * 255; r = np.uint8(r)
                    g = (g - min)/(max - min) * 255; g = np.uint8(g)
                    b = (b - min)/(max - min) * 255; b = np.uint8(b)
                    r = Image.fromarray(r,mode=None)
                    g = Image.fromarray(g,mode=None)
                    b = Image.fromarray(b,mode=None)
                    img = Image.merge('RGB', (r,g,b))
                    img.save(root + "CUTOUTS/" + id[i] + "_DES.jpg")
                else: print("%s not in DES" % id[i])
            except: print("Color image trimmed")
        if survey == "DSS": print("Color images available only for PS1 and DES")
  if i > 0:
    timestep = np.append(timestep,time.time()-start1)
    print("%d/%d time %s/%s seconds" %(i+1,len(list),time.time()-start,np.mean(timestep)*len(list)))
