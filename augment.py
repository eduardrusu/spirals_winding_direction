####################################################################################
# Augment the training set using rotations, zoom and flipping, producing similar numbers of cutouts in each class
####################################################################################

import os
import glob
from PIL import Image
from keras.preprocessing.image import ImageDataGenerator
from keras.preprocessing.image import img_to_array
import imageio
rootCNN = "/home/edi/Desktop/Iye-san/"
root = "/home/edi/Dropbox/Iye-san/"
root_train = root + "training/"
accept = root + "agreement_classifiers.lst"
os.chdir(root)

# select the cutouts with classifications in agrements from the training set and separate them into 
# training_S, training_Z and training_E folders.
accept = np.loadtxt(accept,unpack=True).astype(int)
accept_train = glob.glob(root_train + "*.png")
accept_train = np.array([x.split("/")[-1][:-4] for x in accept_train]).astype(int)
accept_train = np.array(list(set(accept_train) & set(accept[0])))
label_train = np.zeros(len(accept_train))
for i in range(len(accept_train)):
	label_train[i] = accept[1][accept[0]==accept_train[i]]
count_S = len(label_train[label_train==0])
count_Z = len(label_train[label_train==1])
count_E = len(label_train[label_train==2])
print("Training census: ",len(accept_train)," (total), ",count_S," (S), ",count_Z," (Z), ",count_E," (E)")
os.system("rm -f -r %s" % (rootCNN+"training_S"))
os.makedirs(rootCNN+"training_S")
os.system("rm -f -r %s" % (rootCNN+"training_Z"))
os.makedirs(rootCNN+"training_Z")
os.system("rm -f -r %s" % (rootCNN+"training_E"))
os.makedirs(rootCNN+"training_E")
accept_train_S = []
accept_train_Z = []
accept_train_E = []
print("Copying files...")
for i in range(len(label_train)):
	if label_train[i] == 0:
		os.system("cp %s %s" %(root_train+str(accept_train[i])+".png",
rootCNN+"training_S/"+str(accept_train[i])+".png"))
		accept_train_S.append(accept_train[i])
	if label_train[i] == 1:
		os.system("cp %s %s" %(root_train+str(accept_train[i])+".png",
rootCNN+"training_Z/"+str(accept_train[i])+".png"))
		accept_train_Z.append(accept_train[i])
	if label_train[i] == 2:
		os.system("cp %s %s" %(root_train+str(accept_train[i])+".png",
rootCNN+"training_E/"+str(accept_train[i])+".png"))
		accept_train_E.append(accept_train[i])

# Augment the three classes so they have similar numbers of cutouts
# Representative number of augmentations: 8 rotations (by 45deg), zoom around an axis: 
# 0.2,1,1.2 -> 3 -> 9 around both axes -> 72 typical samples
datagen = ImageDataGenerator(rotation_range=360,zoom_range=[0.8,1.1],fill_mode='nearest')
classes = ["training_S/","training_Z/","training_E/"]
samp = 36 # will increase once I solve the memory issues
for j in classes:
	if j == "training_S/": count = count_S; accept = accept_train_S; samples = samp; print("training_S/...")
	if j == "training_Z/": count = count_Z; accept = accept_train_Z; samples = int(count_S/count_Z*samp); print("training_Z/...")
	if j == "training_E/": count = count_E; accept = accept_train_E; samples = int(count_S/count_E*samp); print("training_E/...")
	for k in range(count):
		image = Image.open(rootCNN+j+str(accept[k])+".png")
		data = img_to_array(image)
		data = data.reshape((1, ) + data.shape)
		i = 0
		for batch in datagen.flow(data,save_to_dir=rootCNN+j,save_prefix=str(accept[k]),save_format='png'):    
   			i += 1    
   			if i > samples - 2: break
# augment by flipping
for j in classes:
	os.chdir(rootCNN+j); 
	if j == "training_S/": cutouts_S = glob.glob("*.png"); count_S = len(cutouts_S)
	if j == "training_Z/": cutouts_Z = glob.glob("*.png"); count_Z = len(cutouts_Z)
	if j == "training_E/": cutouts_E = glob.glob("*.png"); count_E = len(cutouts_E)
for j in classes:
	os.chdir(rootCNN+j); 
	if j == "training_S/": cutouts = cutouts_S; count = count_S
	if j == "training_Z/": cutouts = cutouts_Z; count = count_Z
	if j == "training_E/": cutouts = cutouts_E; count = count_E
	print(j+" %s files..." %str(count))
	for k in range(count):
		image = Image.open(rootCNN+j+cutouts[k])
		data = np.array(image)
		data = np.fliplr(data)
		if j == "training_S/": out = rootCNN+"training_Z/"
		if j == "training_Z/": out = rootCNN+"training_S/"
		if j == "training_E/": out = rootCNN+"training_E/"
		imageio.imwrite(out+cutouts[k][:-4]+"_flip.png",data)

