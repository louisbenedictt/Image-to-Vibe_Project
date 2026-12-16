import tensorflow as tf # For loading photos, build and trains the model
import numpy as np
import matplotlib.pyplot as plt
import os # builds file paths
import json # saves the vibe names so another file can read it

# Setup
BASE_DIRECTORY = os.path.dirname(os.path.abspath(__file__)) # finds the folder this script is saved in
DATA_DIRECTORY = os.path.join(BASE_DIRECTORY, "dataset_final") # points to the photo folder
IMAGE_SIZE = (160,160)
BATCH_SIZE = 32 # the model learns 32 photos on one batch
EPOCHS = 10 # the model look at the same trained photos 10 times
CLASS_NAMES = ["nature", "party", "rainy", "sunset"]
tf.keras.utils.set_random_seed(42) # same random choices every run
tf.config.experimental.enable_op_determinism() # same calculation order every run

# Load the photos
def Load_Split(split_name, shuffle):
    folder = os.path.join(DATA_DIRECTORY, split_name)
    return tf.keras.utils.image_dataset_from_directory( # reads all photos, returns groups of (photos, correct vibe numbers)
        folder,
        image_size = IMAGE_SIZE, # 160 x 160 size
        batch_size = BATCH_SIZE, # 32 photos per group
        class_names = CLASS_NAMES, 
        crop_to_aspect_ratio = True, 
        shuffle = shuffle # True: mixed order, False: same order every time
    )

# Build the Model using pretrained MobileNetV2 + add a small new layer for picking the vibe
def Build_Model():
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=IMAGE_SIZE + (3,),
        include_top=False, # removes MobileNetV2's last layer (ImageNet's labels)
        weights="imagenet" # loads what it has learned from ImageNet
    )
    base_model.trainable=False # freezes MobileNetV2's params, only trains new layer
    
    model = tf.keras.Sequential([ # the photo passes through these layers in order
        tf.keras.Input(shape=IMAGE_SIZE + (3,)), # input 160 x 160 coloured photo
        # randomly mirrors and tilts up to 0.05 for each photo (only for training)
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.05), 
        
        tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1), # rescales from pixels 0 - 255 to -1 - 1 (range known for MobileNetV2)
        base_model, # turns the photo into 5 x 5 x 1280 feature numbers
        tf.keras.layers.GlobalAveragePooling2D(), # averaging fits since vibe is about the whole scene
        tf.keras.layers.Dropout(0.2), # randomly ignore 20% of the 1280 numbers so less memorising
        tf.keras.layers.Dense(len(CLASS_NAMES), activation="softmax") # only last layer to be trained, 4 percentages (from CLASS_NAMES) that add up to 100%
    ])
    return model

# Train the Model
def Train(model, train_dataset, validation_dataset):
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy", 
        metrics=["accuracy"] # reports the % of photos that is correct
    )
    history = model.fit(
        train_dataset, # learn from the training dataset 
        validation_data = validation_dataset, # after each epoch, validate on photos which is never being learned
        epochs = EPOCHS
    )
    return history # returns the scores of every epoch (for the charts)

# Plot the learning curve charts
def Plot_History(history):
    for metric in ["accuracy", "loss"]: # makes 2 charts in one loop
        plt.figure()
        plt.plot(history.history[metric], label="train")  
        plt.plot(history.history["val_" + metric], label="validation")
        plt.xlabel("epoch")
        plt.ylabel(metric)
        plt.legend()
        plt.savefig(os.path.join(BASE_DIRECTORY, metric + ".png")) 
        plt.close()
        
# Test on Photos which the Model has never seen
def Evaluate_Model(model, test_dataset):
    loss, accuracy = model.evaluate(test_dataset) # scores the model on all test photos
    print(f"Test Accuracy {round(accuracy * 100, 1)}%")
    true_labels = [] # correct vibe of each test photo
    predicted_labels = [] # predicted vibe for each test photo
    confidences = [] 
    
    for images, labels in test_dataset: # one batch at a time
        probabilities = model.predict(images, verbose=0) # 4 percentages per photo, verbose=0 hides a progress bar
        predicted_labels.extend(np.argmax(probabilities, axis=1)) # the vibe with the highest % is the model guess
        confidences.extend(np.max(probabilities, axis=1)) # how sure the highest %
        true_labels.extend(labels.numpy()) # the correct answers
    
    # shows which vibes get mixed up 
    matrix = tf.math.confusion_matrix(true_labels, predicted_labels)
    print("Confusion Matrix (rows = true vibe, column = predicted vibe)")
    print(CLASS_NAMES)
    print(matrix.numpy())
    
    # Find the wrong predicted photos
    paths = test_dataset.file_paths
    wrong = []
    for i in range(len(paths)):
        if true_labels[i] != predicted_labels[i]:
            wrong.append(i)
            print(f"Wrong: true={CLASS_NAMES[true_labels[i]]}, Predicted={CLASS_NAMES[predicted_labels[i]]} ({confidences[i]:.0%} sure) -> {paths[i]}")
    # shows the wrong photos in one picture            
    if wrong:
        plt.figure(figsize=(4 * len(wrong), 4))
        for n, i in enumerate(wrong):
            plt.subplot(1, len(wrong), n + 1)
            plt.imshow(plt.imread(paths[i]))
            plt.title(f"true: {CLASS_NAMES[true_labels[i]]}\npredicted: {CLASS_NAMES[predicted_labels[i]]} ({confidences[i]:.0%})")
            plt.axis("off")
        plt.tight_layout()
        plt.savefig(os.path.join(BASE_DIRECTORY, "wrong_predictions.png"))
        plt.close()
    
# Save for the web application
def Save_Outputs(model):
    model.save(os.path.join(BASE_DIRECTORY, "vibe_model.keras")) # saves the trained model into one file called vibe_model.keras for the app can predict immediately (from the function in Predictor.py)
    with open(os.path.join(BASE_DIRECTORY, "class_names.json"), "w") as f:
        json.dump(CLASS_NAMES, f) # writes the CLASS_NAMES into class_names.json, so the order of the list can be passed to the app consistently
    print("vibe_model.keras and class_names.json are saved successfully")
    
train_ds = Load_Split("train", shuffle=True)
val_ds = Load_Split("val", shuffle=False)
test_ds = Load_Split("test", shuffle=False)

model = Build_Model()
# prints the layer table (how the model learns)
model.summary()

history = Train(model, train_ds, val_ds)
Plot_History(history)
Evaluate_Model(model, test_ds) 
Save_Outputs(model)