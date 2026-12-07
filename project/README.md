# CSCI 479 - Final Project

**Author:** Luka Karanovic

**Date:** December 6, 2026

**Environment Requirements:** Debian-compatible Linux (or any environment supporting Python 3)

---

## Submission Files Included

* **`project_report.pdf`** The term report for this project, outlining the entire process and all decisions made.
* **`us_wildfire_abt.csv`** The analytics base table (ABT) of the US wildfire dataset used to train the Random Forest model for this project.
* **`abt.py`** A Python script that carries out the process of building the Analytical Base Table (ABT) from the raw Kaggle dataset.
* **`data_exploration.py`** A Python script that carries out the data exploration performed on the ABT.
  * Note: the script will generate a text file, `eda_results.txt` that captures the output of the data exploration of the ABT in a human-readable format.
* **`model.py`** A Python script that handles the data preprocessing, model building (Random Forest), and model evaluation for this project.
  * Note: the script will generate two images, `rf_confusion_matrix.png` and `rf_feature_importance.png`, which are visuals of the confusion matrix and the feature importance rankings for the built Random Forest model.
* **`requirements.txt`**  A text file listing all specific Python libraries needed to run the Python scripts.

---

## Local Setup and Installation

* Follow these steps to create an isolated Python environment and run the script:

### 1. Install System Dependencies

Open a terminal and ensure your system has Python 3, pip, and virtual environment utilities installed:

```bash
sudo apt install python3-pip python3-venv python3-dev
```

### 2. Set Up the Virtual Environment

**Navigate to the project root folder** and create a localized virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

* _Note: Virtual environment folders can create a lot of files which can cause you to exceed the file limit quota on the VIU CSCI servers, so be wary._

### 3. Install Python Dependencies

Upgrade `pip` and install all required libraries exactly as specified in the submission package:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Build the Model

#### Python Script

1. Navigate to the project root folder.
2. Ensure the ABT is named `us_wildfire_abt.csv` and is in the project root folder.
    * If you do not have the ABT file yourself:
        1. Download the raw dataset [https://www.kaggle.com/datasets/firecastrl/us-wildfire-dataset](here).
        2. Move the raw dataset into the project root folder, ensure it is named `Wildfire_Dataset.csv`.
        3. Type `python3 abt.py` in the terminal to convert the raw dataset into the ABT.
3. Run any of the following scripts by typing:
    * `python3 data_exploration.py` in the terminal to view the data exploration results.
    * `python3 model.py` in the terminal to build the model and view the evaluation metrics.
    * _If `python3` doesn't work, try replacing it with `py` or `python`_
4. Analyze the outputted results in the terminal and/or the outputted files located in the project root folder.
