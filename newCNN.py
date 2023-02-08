####################################################################################
# Adapted from Ken-Ichi Tadaki (Tadaki et al. 2020, MNRAS, 496, 4276)
# This code uses CNNs to train, validate, and classify the galaxies into S, Z and E.
# Run after augment.py
####################################################################################

# initialize GPU support

import os
# run the next line in order to use GPU on MacOS in the plaidml environment
#os.environ["KERAS_BACKEND"] = "plaidml.keras.backend"

# run the following in Ubuntu to avoid GPU memory overload
import tensorflow as tf
physical_devices = tf.config.experimental.list_physical_devices('GPU')
assert len(physical_devices) > 0, "Not enough GPU hardware devices available"
config = tf.config.experimental.set_memory_growth(physical_devices[0], True)


import numpy as np
import glob
import time
from PIL import Image
from keras.utils.np_utils import to_categorical
from keras.models import Sequential, load_model
from keras.layers import InputLayer, Activation, Dense, Dropout, Convolution2D, Flatten, MaxPooling2D
from keras.optimizers import Adam
from keras.callbacks import EarlyStopping, ModelCheckpoint
print("Starting...")
start = time.time()

# create lists of training and validation cutouts, as well as corresponding labels, for those cutouts with robust human classification

#rootCNN = "/home/edi/Desktop/Iye-san/"
rootCNN = "/home/cerusu/trainingUbuntu/"
#root = "/home/edi/Dropbox/Iye-san/"
root = "/home/cerusu/trainingUbuntu/results/"
root_train_S = rootCNN + "training_S/"
root_train_Z = rootCNN + "training_Z/"
root_train_E = rootCNN + "training_E/"
root_val = root + "validation/"
accept = root + "agreement_classifiers.lst"
os.system(f'mkdir {root}')
os.system(f'mkdir {root_train_S}')
os.system(f'mkdir {root_train_Z}')
os.system(f'mkdir {root_train_E}')
os.system(f'mkdir {root_val}')
os.chdir(root)

# augmented training set
accept_train_S = glob.glob(root_train_S + "*.png")
accept_train_S = np.array(accept_train_S)
accept_train_Z = glob.glob(root_train_Z + "*.png")
accept_train_Z = np.array(accept_train_Z)
accept_train_E = glob.glob(root_train_E + "*.png")
accept_train_E = np.array(accept_train_E)
label_train_S = np.zeros(len(accept_train_S))
label_train_Z = np.ones(len(accept_train_Z))
label_train_E = 2*np.ones(len(accept_train_E))
accept_train = np.r_[accept_train_S,accept_train_Z,accept_train_E]
label_train = np.r_[label_train_S,label_train_Z,label_train_E]
# validation set
accept = np.loadtxt(accept,unpack=True).astype(int)
accept_val = glob.glob(root_val + "*.png")
accept_val = np.array([x.split("/")[-1][:-4] for x in accept_val]).astype(int)
accept_val = np.array(list(set(accept_val) & set(accept[0])))
label_val = np.zeros(len(accept_val))
for i in range(len(accept_val)):
	label_val[i] = accept[1][accept[0]==accept_val[i]]

print("Training census: ",len(accept_train)," (total), ",len(label_train[label_train==0])," (S), ",len(label_train[label_train==1])," (Z), ",len(label_train[label_train==2])," (E)")
print("Validation census: ",len(accept_val)," (total), ",len(label_val[label_val==0])," (S), ",len(label_val[label_val==1])," (Z), ",len(label_val[label_val==2])," (E)")

label_train = to_categorical(label_train)
label_val = to_categorical(label_val)

# Read and process the cutouts

imglst_train = []
imglst_val = []
from sys import getsizeof
print("Reading validation cutouts and augmented training set cutouts...")
for i in range(len(accept_train)):
	if i % 1000 == 0: print(i)
	image = np.array(Image.open(accept_train[i]))
	image = image.reshape(128,128,1)
	imglst_train.append(image / 255.)
for i in range(len(accept_val)):
	image = np.array(Image.open(root_val + str(accept_val[i])+".png"))
	image = image.reshape(128,128,1)
	imglst_val.append(image / 255.)
print(getsizeof(imglst_train))
imglst_train = np.array(imglst_train)
print(getsizeof(imglst_train))
imglst_val = np.array(imglst_val)
print("Ran in {} seconds".format(time.time() - start))

# Initialize the CNN

model = Sequential()
model.add(InputLayer(input_shape=(128,128,1)))
model.add(Convolution2D(32, (5, 5), activation='relu'))
model.add(Convolution2D(64, (5, 5), activation='relu'))
model.add(MaxPooling2D(pool_size=(4, 4)))
model.add(Convolution2D(128, (3, 3), activation='relu'))
model.add(Convolution2D(128, (3, 3), activation='relu'))
model.add(MaxPooling2D(pool_size=(2, 2)))
model.add(Dropout(0.2))
model.add(Flatten())
model.add(Dense(3200, activation='relu'))
model.add(Dropout(0.5))
model.add(Dense(3200, activation='relu'))
model.add(Dropout(0.5))
model.add(Dense(3, activation='softmax'))

opt = Adam(lr=2e-5)
model.compile(loss="categorical_crossentropy", optimizer=opt, metrics=["accuracy"])

baseSaveDir = rootCNN + "CNN/"
os.system("rm -f -r %s" % baseSaveDir)
os.mkdir(baseSaveDir)
es_cb = EarlyStopping(monitor='val_loss', patience=10, verbose=1, mode='auto')
chkpt = os.path.join(baseSaveDir, '{epoch:02d}-{val_loss:.3f}.h5')
cp_cb = ModelCheckpoint(filepath = chkpt, monitor='val_loss', verbose=1, save_best_only=True, mode='auto')

# Train the CNN

history=model.fit(imglst_train, label_train, epochs=60, batch_size=256, verbose=1,callbacks=[cp_cb],shuffle=True, validation_data=(imglst_val, label_val))
model.summary()
model.save(baseSaveDir+'lastepoch.h5')

print("acc=",history.history['accuracy'])
print("val_acc=",history.history['val_accuracy'])
print("loss=",history.history['loss'])
print("val_loss=",history.history['val_loss'])

f=open("training.txt","a")
f.write("# result\n")
f.write("acc="+str(history.history['accuracy']))
f.write("\n")
f.write("val_acc="+str(history.history['val_accuracy']))
f.write("\n")
f.write("loss="+str(history.history['loss']))
f.write("\n")
f.write("val_loss="+str(history.history['val_loss']))
f.write("\n")
f.close()
print("Ran in {} seconds".format(time.time() - start))

# Use the CNN to make predictions

#model1 = load_model(rootCNN+'CNN/lastepoch.h5')
f1=open('CNNpredictions.cat','w')
id = accept_val
for i in range(len(id)):
	print(i,'/',len(id))
	image = np.array(Image.open(root_val + str(accept_val[i])+".png"))
	image = image.reshape(128,128,1)
	result = model.predict_classes(np.array([image / 255.]))
	prob = model.predict_proba(np.array([image / 255.]))
	text = "%d %d %4.3f %4.3f %4.3f\n" % (id[i],result[0],prob[0][0],prob[0][1],prob[0][2])
	f1.write(text)
f1.close()
print("Ran in {} seconds".format(time.time() - start))
