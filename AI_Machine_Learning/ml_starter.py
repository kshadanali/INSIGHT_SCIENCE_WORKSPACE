"""Beginner-friendly AI & ML starter script using Scikit-learn."""

from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def main() -> None:
    # 1. Generate a reproducible synthetic binary classification dataset (offline)
    X, y = make_classification(
        n_samples=300,
        n_features=6,
        n_informative=4,
        n_redundant=1,
        random_state=42,
    )

    # 2. Split into training (80%) and testing (20%) sets with balanced class ratios
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # 3. Combine scaling and model into a Pipeline to avoid data leakage
    pipeline = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(random_state=42)),
        ]
    )

    # 4. Train the model and generate predictions on unseen test data
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    # 5. Evaluate model performance
    accuracy = accuracy_score(y_test, y_pred)
    print("=== Baseline Classifier (Logistic Regression) ===")
    print(f"Training samples : {len(X_train)}")
    print(f"Test samples     : {len(X_test)}")
    print(f"Test accuracy    : {accuracy:.3f}\n")
    print("Classification report:")
    print(classification_report(y_test, y_pred, digits=3))


if __name__ == "__main__":
    main()
