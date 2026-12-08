import os
import random
import shutil #copy file photo to the new folder

# This will extract the absolute path of the file we are currently working on (split_data.py)
base_path = os.path.dirname(os.path.abspath(__file__))
# It will join the path from base_path with the dataset_clean or dataset_final
clean_folder = os.path.join(base_path, "dataset_clean")
final_folder = os.path.join(base_path, "dataset_final")

# This is the category of vibes that we will use 
categories = ["nature", "party", "rainy", "sunset"]
seed = 42
random.seed(seed)

for category in categories :
    #It will join the path from the clean_folder then the category(nature,rain,party,sunset)
    src_folder = os.path.join(clean_folder,category)
    # put in list 
    file = [x for x in os.listdir(src_folder) if os.path.isfile(os.path.join(src_folder,x))]
    random.shuffle(file)

    total = len(file)
    file_train = int(total * 0.7)
    file_validation = file_train + int(total * 0.15)

    # Put in dictionaries
    splits={"train":file[:file_train],"val":file[file_train:file_validation],"test":file[file_validation:]}

    for split_name,split_file in splits.items():
        # It will join the path from final folder then split_name(train,val,test) and category(nature,rain,sunset,party)
        result_folder = os.path.join(final_folder,split_name,category)
        # Created nested folder structured based on path
        os.makedirs(result_folder,exist_ok=True)
        #copy the data into the result_folder
        for data in split_file :
            shutil.copy2(os.path.join(src_folder,data),os.path.join(result_folder,data))

    print(f"{category} (Total:{total}) using for Train is {len(splits['train'])}, using for validation is {len(splits['val'])}, using for test is {len(splits['test'])}")