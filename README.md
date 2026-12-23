# CivicLens AI
Run: Windows: double-click run.bat (or type .\run.bat in the VS Code terminal). Mac/Linux: sh run.sh
Needs Python 3.10+ and internet on the first run. Opens at http://localhost:8501

Demo logins: admin / admin123. Officers: works, water, sanitation, electric, office (password officer123).
Register citizen accounts in the app. Each complaint needs a photo, address and PIN code; GPS is optional. Change demo passwords for real use.

Retrain: python train.py   (or python train.py yourfile.csv with columns text,category)
Data: data/complaints.csv is synthetic sample data made by make_dataset.py. Scores are in model/report.txt.
Optional real dataset (may need IEEE DataPort access):
https://ieee-dataport.org/documents/bilingual-civic-complaint-classification-dataset-english-and-marathi-public-service
Its category names differ; update DEPT in app.py before using it.
