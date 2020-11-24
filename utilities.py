#################################################################################
# Cristian Eduard Rusu, 2020 August 21
# This file should not be run as is (e.g., python utilities.py), but instead the
# user should run from it code snippets, as necessary. This is useful to run
# after cutouts.py, to produce various lists of cutouts.
#################################################################################

# OPEN THE PNG SINGLE COLOR CUTOUTS
png = Image.open("/Users/cerusu/Dropbox/Iye-san/PS1/PGC073199a.png").convert("L")
png = np.array(png)

# CREATE THE LIST OF CUTOUTS
import glob
import os
root = "/Volumes/Elements/Iye-san/DES/"
os.chdir(root)
des = glob.glob("*.png")
np.savetxt(root+"des.lst",des,fmt="%s")
root = "/Volumes/Elements/Iye-san/ORIGINALS/"
os.chdir(root)
originals = glob.glob("*.npy")
np.savetxt(root+"originals.lst",originals,fmt="%s")
root = "/Volumes/Elements/Iye-san/PS1_i/"
os.chdir(root)
ps1_i = glob.glob("*.png")
np.savetxt(root+"ps1_i.lst",ps1_i,fmt="%s")

# CHECK FOR MISSING CUTOUTS, COUNT CUTOUTS
from __future__ import print_function
import numpy as np
import pandas as pd
root = "/Users/cerusu/Dropbox/Iye-san/"
lst = pd.read_excel(root + "leda20200109B.xlsx")
lst = lst[:136199]
id = lst['objname'].values.tolist()
ra = np.array(lst['ra2000'].values.tolist())
dec = np.array(lst['de2000'].values.tolist())
originals=pd.read_csv("originals.lst")
originals=[x[0].split("_")[0] for x in originals.values.tolist()]
ps1=pd.read_csv("ps1.lst")
ps1=[x[0].split("_")[0] for x in ps1.values.tolist()]
dss=pd.read_csv("dss.lst")
dss=[x[0].split("_")[0] for x in dss.values.tolist()]
des=pd.read_csv("des.lst")
des=[x[0].split("_")[0] for x in des.values.tolist()]
print(len(originals)); originals=np.unique(originals); print(len(originals))
print(len(ps1)); ps1=np.unique(ps1); print(len(ps1))
print(len(dss)); dss=np.unique(dss); print(len(dss))
print(len(des)); des=np.unique(des); print(len(des))
print(len(np.intersect1d(ps1,des)))
set(id)-set(originals)
print(len(set(id) - (set(ps1) | set(des))))
print(len(set(dss) - (set(ps1) | set(des))))
ps1des = set(ps1) | set(des)
ps1des=np.array(list(ps1des))
dec=np.array(dec)
id=np.array(id)
dec_ps1des=np.array([])
for i in range(len(ps1des)):
	if i % 1000 == 0: print(i)
	dec_ps1des=np.append(dec_ps1des,dec[id==ps1des[i]])
print(len(dec_ps1des[dec_ps1des>0]))
print(len(dec_ps1des[dec_ps1des<0]))
desmissing=set(id)-set(des); desmissing=np.array(list(desmissing))
id=np.array(id)
ra_desmissing=np.array([])
dec_desmissing=np.array([])
for i in range(len(desmissing)):
	if i % 1000 == 0: print(i)
	ra_desmissing=np.append(ra_desmissing,ra[id==desmissing[i]][0])
	dec_desmissing=np.append(dec_desmissing,dec[id==desmissing[i]][0])
ra_desmissing_ = ra_desmissing[((ra_desmissing < 102) | (ra_desmissing > 297))\
 & ((dec_desmissing > -66) & (dec_desmissing < 7) )]
dec_desmissing_ = dec_desmissing[((ra_desmissing < 102) | (ra_desmissing > 297))\
 & ((dec_desmissing > -66) & (dec_desmissing < 7) )]
print(len(ra_desmissing_))
import pylab as plt
plt.scatter(ra_desmissing_,dec_desmissing_,s=5,marker='+'); plt.show()
set(id)-set(dss)

# RETRY TO DOWNLOAD MISSING CUTOUTS
missingps1des = np.array(list(set(id) - (set(ps1) | set(des))))
np.savetxt('missingps1des.lst',missingps1des,fmt="%s")
import pandas as pd
df=pd.read_csv("missingps1des.lst",header=None)
missingps1des=np.array([x[0] for x in df.values.tolist()])
missingra=np.array([])
missingdec=np.array([])
missingdiameter=np.array([])
id=np.array(id)
for i in range(len(missingps1des)):
	missingra=np.append(missingra,ra[id==missingps1des[i]])
	missingdec=np.append(missingdec,dec[id==missingps1des[i]])
	missingdiameter=np.append(missingdiameter,diameter[id==missingps1des[i]])
	#print(i+1,len(missingra))
ra=missingra
dec=missingdec
diameter=missingdiameter
id=missingps1des
list=missingps1des
# at this point, the user should run the code snippet inside the main for loop of cutouts.py

# CHECKING FOR FLAGS
import numpy as np
import pandas as pd
des=pd.read_csv("des.lst")
des=[x[0] for x in des.values.tolist()]
offset=np.array([])
largegalcomp=np.array([])
maskedartifact=np.array([])
nosource=np.array([])
for i in range(len(des)):
	if "offset" in des[i]: offset=np.append(offset,des[i])
	if "largegalcomp" in des[i]: largegalcomp=np.append(largegalcomp,des[i])
	if "maskedartifact" in des[i]: maskedartifact=np.append(maskedartifact,des[i])
	if "nosource" in des[i]: nosource=np.append(nosource,des[i])
np.savetxt("DES_offset.lst",offset,fmt="%s")
np.savetxt("DES_largegalcomp.lst",largegalcomp,fmt="%s")
np.savetxt("DES_maskedartifact.lst",maskedartifact,fmt="%s")
np.savetxt("DES_nosource.lst",nosource,fmt="%s")

# CONVERT DIFFERENT TYPES OF GRADING
import pandas as pd
import numpy as np
lst = pd.read_excel("Rusu2000imagesJudges.xlsx",header=None)
lst_id = np.array(["%d.png" %x[0] for x in lst.values.tolist()])
lst_grade = np.array([x[1] for x in lst.values.tolist()])
lst_grade[lst_grade == 'S'] = 0
lst_grade[lst_grade == 'Z'] = 1
lst_grade[lst_grade == 'X'] = 2
lst_grade[lst_grade == 'X:'] = 2
lst_grade[lst_grade == 'S:'] = 3
lst_grade[lst_grade == 'Z:'] = 3
np.savetxt("record_position_Iye.txt",np.c_[lst_id,lst_grade],fmt="%s %s")
import pandas as pd
import numpy as np
lst = pd.read_excel("classify_fukumoto_20200907.xlsx")
lst_id = np.array(["%d.png" %x[0] for x in lst.values.tolist()])
lst_grade_S = np.array([x[1] for x in lst.values.tolist()])
lst_grade_Z = np.array([x[2] for x in lst.values.tolist()])
lst_grade_E = np.array([x[3] for x in lst.values.tolist()])
lst_grade_U = np.array([x[4] for x in lst.values.tolist()])
lst_grade_S[np.isnan(lst_grade_S)] = 0
lst_grade_Z[np.isnan(lst_grade_Z)] = 0
lst_grade_E[np.isnan(lst_grade_E)] = 0
lst_grade_U[np.isnan(lst_grade_U)] = 0
lst_grade = lst_grade_S * 0 - 1
lst_grade[lst_grade_S == 1] = 0
lst_grade[lst_grade_Z == 1] = 1
lst_grade[lst_grade_E == 1] = 2
lst_grade[lst_grade_U == 1] = 3
lst_grade = lst_grade.astype(int)
np.savetxt("record_position_Fukumoto.txt",np.c_[lst_id,lst_grade],fmt="%s %s")
