import os
# run in order to use GPU on MacOS in the plaidml environment
#os.environ["KERAS_BACKEND"] = "plaidml.keras.backend"

from keras.models import Sequential, load_model
from keras.layers import InputLayer, Activation, Dense, Dropout, Convolution2D, Flatten, MaxPooling2D
from keras.utils.np_utils import to_categorical
from keras.optimizers import Adam
from keras.callbacks import EarlyStopping, ModelCheckpoint
import numpy as np
from PIL import Image
import time
from keras.optimizers import Adagrad
from keras import regularizers
import shutil

# run on Ubuntu to avoid GPU memory overload
import tensorflow as tf
physical_devices = tf.config.experimental.list_physical_devices('GPU')
assert len(physical_devices) > 0, "Not enough GPU hardware devices available"
config = tf.config.experimental.set_memory_growth(physical_devices[0], True)

image_list = []
label_list = []

print("Starting")
start = time.time()

for dir in os.listdir("train"):
    dir1 = "train/" + dir
    label = -99
    if dir == "non":
        label = 0
    elif dir == "S":
        label = 1
    elif dir == "Z":
        label = 2
    i = 1
    for file in os.listdir(dir1):
        label_list.append(label); print(i); i += 1;
        filepath = dir1 + "/" + file
        image = np.array(Image.open(filepath).resize((64,64)))
        image = image.reshape(64,64,1)
        image_list.append(image / 255.)

print("Step 1 done")
print("Ran in {} seconds".format(time.time() - start))

image_list = np.array(image_list)
label_list = to_categorical(label_list)
val_image_list = []
val_label_list = []

for dir in os.listdir("val"):
    dir1 = "val/" + dir
    label = -99
    if dir == "non":
        label = 0
    elif dir == "S":
        label = 1
    elif dir == "Z":
        label = 2
    for file in os.listdir(dir1):
        val_label_list.append(label)
        filepath = dir1 + "/" + file
        image = np.array(Image.open(filepath).resize((64,64)))
        image = image.reshape(64,64,1)
        val_image_list.append(image / 255.)

print("Step 2 done")
print("Ran in {} seconds".format(time.time() - start))

val_image_list = np.array(val_image_list)
val_label_list = to_categorical(val_label_list)

model = Sequential()
model.add(InputLayer(input_shape=(64,64,1)))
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

baseSaveDir = "./CNN/"
es_cb = EarlyStopping(monitor='val_loss', patience=10, verbose=1, mode='auto')
chkpt = os.path.join(baseSaveDir, '{epoch:02d}-{val_loss:.3f}.h5')
cp_cb = ModelCheckpoint(filepath = chkpt, monitor='val_loss', verbose=1, save_best_only=True, mode='auto')

history=model.fit(image_list, label_list, epochs=60, batch_size=256, verbose=1,callbacks=[cp_cb],shuffle=True, validation_data=(val_image_list, val_label_list))
model.summary()
#model.save('CNN/lastepoch.h5')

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

#model1 = load_model('CNN/lastepoch.h5')

f1=open('S18A_W03_i20_CNN.cat','a')

id = np.loadtxt("S18A_W03_i20_id.cat",dtype='int64')
dir1 = "JPG_S18A_W03_i20/"
for n in range(len(id)):
	print(n,'/',len(id)); filepath = dir1 + str(id[n]) + '.jpg'
	image = np.array(Image.open(filepath).resize((64,64)))
	image = image.reshape(64,64,1)
	result = model.predict_classes(np.array([image / 255.]))
	prob = model.predict_proba(np.array([image / 255.]))
	text="%d %d %4.3f %4.3f %4.3f\n" % (id[n],result[0],prob[0][0],prob[0][1],prob[0][2])
	f1.write(text)
f1.close()
print("Ran in {} seconds".format(time.time() - start))


