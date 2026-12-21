"""Beginner-friendly machine learning workflow using Scikit-learn."""

import numpy as np
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def build_classifier_pipeline() -> Pipeline:
    """Create a leak-free Pipeline combining feature scaling and Logistic Regression."""
    return Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(max_iter=500, random_state=42)),
        ]
    )


def main() -> None:
    # 1. Load the built-in Iris dataset (offline, no downloads required)
    iris = load_iris()
    X, y = iris.data, iris.target
    class_names = list(iris.target_names)

    # 2. Split into stratified training (80%) and testing (20%) subsets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # 3. Build and evaluate the pipeline using 5-fold cross-validation on training data
    pipeline = build_classifier_pipeline()
    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=5, scoring="accuracy")

    # 4. Fit on full training split and evaluate on the held-out test set
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    test_acc = accuracy_score(y_test, y_pred)

    print("=== Scikit-learn Classification Toolkit (Iris Dataset) ===")
    print(f"Total samples    : {X.shape[0]} rows, {X.shape[1]} features")
    print(f"Train / Test     : {len(X_train)} / {len(X_test)}")
    print(f"5-fold CV acc    : {cv_scores.mean():.3f} +/- {cv_scores.std():.3f}")
    print(f"Test accuracy    : {test_acc:.3f}")
    print("\nClassification report:")
    print(classification_report(y_test, y_pred, target_names=class_names, digits=3))

    # 5. Demonstrate predicting a single new flower measurement
    sample_flower = np.array([[5.1, 3.5, 1.4, 0.2]])
    predicted_idx = int(pipeline.predict(sample_flower)[0])
    print(
        f"Sample prediction for {sample_flower.tolist()[0]} -> "
        f"{class_names[predicted_idx]}"
    )


if __name__ == "__main__":
    main()
