# 🚖 Cab Fare Prediction System

## Overview

The Cab Fare Prediction System is a machine learning-based web application developed using Python and Streamlit. The project predicts taxi fares based on trip-related information using a trained machine learning model. The system helps users estimate cab fares accurately through an interactive and user-friendly interface.

## Project Structure

```text
cab_fare-main/
│
├── data/
├── models/
│   └── model_train.py
├── pages/
│   ├── fare_prediction.py
│   ├── insights.py
│   └── visualization.py
├── src/
│   ├── prediction_service.py
│   └── preprocess3.py
├── home.py
├── style.css
├── requirements.txt
└── README.md
```

## Dataset

The full dataset is available on Kaggle:

https://www.kaggle.com/datasets/sabaruk/auto-fare/data

Download the dataset and place the CSV file inside the `data/` folder before running the project.

## Installation

1. Clone the repository:

```bash
git clone https://github.com/your-username/cab-fare-prediction.git
```

2. Navigate to the project directory:

```bash
cd cab-fare-prediction
```

3. Install the required packages:

```bash
pip install -r requirements.txt
```

4. Run the application:

```bash
streamlit run home.py
```

## Required Packages

* Python
* Streamlit
* Pandas
* NumPy
* Scikit-learn
* Matplotlib
* Plotly

## Author

**Saba Ruk**

Master of Computer Applications (MCA)

Final Year Project

https://www.kaggle.com/datasets/sabaruk/auto-fare/data

Download the dataset and place the CSV file inside the `data/` folder before running the project.

## Installation

```bash
pip install -r requirements.txt
