import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt
import os
import json

BASE_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
DATA_DIRECTORY = os.path.join(BASE_DIRECTORY, "dataset_final")
IMAGE_SIZE = (160,160)
BATCH_SIZE = 32
EPOCHS = 10
CLASS_NAMES = ["nature", "party", "rainy", "sunset"]
tf.keras.utils.set_random_seed(42)               # same random choices every run
tf.config.experimental.enable_op_determinism()   # same calculation order every run

# Load the photos
def Load_Split(split_name, shuffle):
    folder = os.path.join(DATA_DIRECTORY, split_name)
    return tf.keras.utils.image_dataset_from_directory(
        folder,
        image_size = IMAGE_SIZE,
        batch_size = BATCH_SIZE,
        class_names = CLASS_NAMES,
        crop_to_aspect_ratio = True,
        shuffle = shuffle
    )

# Build the Model using pretrained MobileNetV2 + add a small new layer for picking the vibe???
def Build_Model():
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=IMAGE_SIZE + (3,),
        include_top=False, # remove WHAT?
        weights="imagenet" # laod what it alr learned?
    )
    base_model.trainable=False # Freeze the weights
    
    model = tf.keras.Sequential([
        tf.keras.Input(shape=IMAGE_SIZE + (3,)),
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.05), # or should I use 0.2 like in the tutorial?
        tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1), # from the tutorial, rescale from pixels 0-255 to -1-1
        base_model, # The loaded photo? 5x5x1280 features?
        tf.keras.layers.GlobalAveragePooling2D(), # one list of 1280 numbers?
        tf.keras.layers.Dropout(0.2), # randomly ignore 20% so less memorising
        tf.keras.layers.Dense(len(CLASS_NAMES), activation="softmax") # why 4 and use softmax
    ])
    return model

# Train the Model from the training photos
def Train(model, train_dataset, validation_dataset):
    # why not use like in the tutorial? base_learning rate... so on
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy", # what is dis crossentropy and how it works
        metrics=["accuracy"]
    )
    history = model.fit(
        train_dataset, # learn from the training dataset 
        validation_data = validation_dataset, # after each epoch, check on photos it never learns from
        epochs = EPOCHS
    )
    return history

# Plot the learning curves
# Accuracy and Loss per Epoch (train vs validation data as PNG pictures) WHY USE PNG THO
# WHY NOT COPY FROM TUTORIAL?
def Plot_History(history):
    for metric in ["accuracy", "loss"]:
        plt.figure()
        plt.plot(history.history[metric], label="train") # shall explain the loop or not, explain first to me
        plt.plot(history.history["val_" + metric], label="validation")
        plt.xlabel("epoch")
        plt.ylabel(metric)
        plt.legend()
        plt.savefig(os.path.join(BASE_DIRECTORY, metric + ".png")) # what is dis
        plt.close()
        
# Test on Photos which the Model has never seen
# Shows model's test accuracy and the confusion matrix? for what purpose we show this
def Evaluate_Model(model, test_dataset):
    loss, accuracy = model.evaluate(test_dataset) # for what the loss and accuracy variable here?
    print(f"Test Accuracy {round(accuracy * 100, 1)}%")
    true_labels = []
    predicted_labels = [] # what are these emppty lists for?
    confidences = []
    
    for images, labels in test_dataset: # validating the dataset one batch at a time?
        probabilities = model.predict(images, verbose=0) # what is verbose and what is this model.predict for and why need to store in probabilities
        predicted_labels.extend(np.argmax(probabilities, axis=1)) # highest probability huh?
        confidences.extend(np.max(probabilities, axis=1))
        true_labels.extend(labels.numpy()) # tensor to numpy
    
    matrix = tf.math.confusion_matrix(true_labels, predicted_labels)
    print("Confusion Matrix (rows = true vibe, column = predicted vibe)")
    print(CLASS_NAMES)
    print(matrix.numpy())
    
    # Find the wrong photos. test_ds is not shuffled, so file_paths
    paths = test_dataset.file_paths
    wrong = []
    for i in range(len(paths)):
        if true_labels[i] != predicted_labels[i]:
            wrong.append(i)
            print(f"Wrong: true={CLASS_NAMES[true_labels[i]]}, "
                  f"Predicted={CLASS_NAMES[predicted_labels[i]]} "
                  f"({confidences[i]:.0%} sure) -> {paths[i]}"
                  )
       # NEW: save the wrong photos side by side as one picture
    if wrong:
        plt.figure(figsize=(4 * len(wrong), 4))
        for n, i in enumerate(wrong):
            plt.subplot(1, len(wrong), n + 1)
            plt.imshow(plt.imread(paths[i]))
            plt.title(f"true: {CLASS_NAMES[true_labels[i]]}\n"
                      f"predicted: {CLASS_NAMES[predicted_labels[i]]} ({confidences[i]:.0%})")
            plt.axis("off")
        plt.tight_layout()
        plt.savefig(os.path.join(BASE_DIRECTORY, "wrong_predictions.png"))
        plt.close()
        print("Saved wrong_predictions.png")
    
# Save for the web application
# basically what is this function for?
# save the trained model and the label order for the predictor? you mean so predictor.py can use this model? and how can that work
def Save_Outputs(model):
    model.save(os.path.join(BASE_DIRECTORY, "vibe_model.keras")) # is this mean we save the model name file as vibe_model.keras?
    with open(os.path.join(BASE_DIRECTORY, "class_names.json"), "w") as f:
        json.dump(CLASS_NAMES, f) # does this mean we take the CLASS_NAMES into JSON file? how pls i dont fully understand this yet
    print("vibe_model.keras and class_names.json are saved successfully")
    
train_ds = Load_Split("train", shuffle=True)
val_ds = Load_Split("val", shuffle=False)
test_ds = Load_Split("test", shuffle=False)

model = Build_Model()
model.summary()

history = Train(model, train_ds, val_ds)
Plot_History(history)
Evaluate_Model(model, test_ds) # run this only once I am happy with my settings? what does that mean and how to check it
Save_Outputs(model)