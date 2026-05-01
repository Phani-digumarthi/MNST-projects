from flask import Flask, request, render_template
import pandas as pd
import numpy as np
import matplotlib
from sklearn.datasets import load_iris
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import plot_tree
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
import os

app = Flask(__name__)
if not os.path.exists('static'):
    os.makedirs('static')

@app.route('/')
def index():
    return render_template('index1.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    algorithm = request.form.get('algorithm')
    messages = []
    tree_image_path = None

    if 'file' not in request.files:
        return load_iris()      

    file = request.files['file']
    if file.filename == '':
        return pd.read_csv("Iris.csv")

    df = pd.read_csv(file)
    features = df.iloc[:, :-1].values
    target = df.iloc[:, -1].values
    messages.append("Using uploaded dataset.")

    def find_s(features, target):
        hypothesis = None
        for i, val in enumerate(target):
            if val == "Yes":
                hypothesis = features[i].copy()
                break
        if hypothesis is None:
            messages.append("No positive examples found.")
            return None, messages
        for i, val in enumerate(features):
            if target[i] == "Yes":
                for x in range(len(hypothesis)):
                    if val[x] != hypothesis[x]:
                        hypothesis[x] = '?'
        messages.append("FIND-S Hypothesis: " + str(hypothesis))
        return hypothesis.tolist()

    def candidate_elimination(features, target):
        specific_h = features[0].copy()
        general_h = [["?" for _ in range(len(specific_h))] for _ in range(len(specific_h))]
        for i, h in enumerate(features):
            if target[i] == "Yes":
                for x in range(len(specific_h)):
                    if h[x] != specific_h[x]:
                        specific_h[x] = '?'
                        general_h[x][x] = '?'
            else:
                for x in range(len(specific_h)):
                    if h[x] != specific_h[x]:
                        general_h[x][x] = specific_h[x]
                    else:
                        general_h[x][x] = '?'
        general_h = [g for g in general_h if g != ['?'] * len(specific_h)]
        messages.append("Final Specific Hypothesis: " + str(specific_h))
        messages.append("Final General Hypotheses: " + str(general_h))
        return specific_h.tolist(), general_h

    if algorithm == 'knn':
        features_train, features_test, target_train, target_test = train_test_split(features, target, test_size=0.2)
        model = KNeighborsClassifier(n_neighbors=3)
        model.fit(features_train, target_train)
        predictions = model.predict(features_test)
        messages.append("KNN model trained and predictions made.")

    elif algorithm == 'decision_tree':
        features_train, features_test, target_train, target_test = train_test_split(features, target, test_size=0.2)
        model = DecisionTreeClassifier(criterion='entropy', max_depth=5)
        model.fit(features_train, target_train)
        predictions = model.predict(features_test)
        messages.append("Decision Tree model trained and predictions made.")
        
        # Saving decision tree image
        plt.figure(figsize=(12, 8))
        plot_tree(model, filled=True)
        tree_image_path = 'static/decision_tree.png'
        plt.savefig(tree_image_path)
        plt.close()

    elif algorithm == 'find_s':
        specific_hypothesis = find_s(features, target)
        predictions = [specific_hypothesis]

    elif algorithm == 'candidate_elimination':
        specific_hypothesis, general_hypothesis = candidate_elimination(features, target)
        predictions = [specific_hypothesis, general_hypothesis]
    else:
        return "Algorithm not supported"

    return render_template('result1.html', messages=messages, predictions=predictions, tree_image_path=tree_image_path)

if __name__ == '_main_':
    app.run(debug=True)