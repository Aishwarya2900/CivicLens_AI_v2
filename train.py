import sys, joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split, GroupShuffleSplit
from sklearn.pipeline import make_pipeline, make_union

df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/complaints.csv").dropna()
if "phrase_id" in df:   # test on phrases the model has never seen
    tr, te = next(GroupShuffleSplit(1, test_size=0.2, random_state=42).split(df, groups=df.phrase_id))
    a, b = df.iloc[tr], df.iloc[te]
else:
    a, b = train_test_split(df, test_size=0.2, stratify=df.category, random_state=42)
model = make_pipeline(
    make_union(TfidfVectorizer(ngram_range=(1, 2), stop_words="english"),
               TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))),
    LogisticRegression(max_iter=2000, C=5))
model.fit(a.text, a.category)
report = classification_report(b.category, model.predict(b.text), zero_division=0)
print(report)
open("model/report.txt", "w").write(report)
model.fit(df.text, df.category)
joblib.dump(model, "model/classifier.joblib")
print("Saved model/classifier.joblib")
