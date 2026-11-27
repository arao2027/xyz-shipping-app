XYZ SHIPPING ASSISTANT - WEB APP (starter version)
=================================================

HOW TO RUN IT
  1. Install Python (python.org), then open a terminal in this folder.
  2. pip install -r requirements.txt
  3. streamlit run app.py
  The app opens in your browser at http://localhost:8501

FILES
  app.py                 The web page (Person 3)
  find_warehouse.py      Picks the warehouse (Person 1)  - do not edit
  warehouse_lookup.csv   Data for find_warehouse.py      - keep in this folder
  pricing.py             Predicts the FedEx charge (Person 2 - currently a PLACEHOLDER)
  requirements.txt       What to install

FOR PERSON 2 (pricing model)
  Open pricing.py. Replace the body of predict_charge() with your model and set
  IS_PLACEHOLDER = False. Keep the function name and inputs the same.
  If your model needs a saved file (e.g. model.pkl), put it in this folder and
  add any extra libraries (scikit-learn, xgboost, joblib...) to requirements.txt.
  If your model needs an input the app doesn't ask for yet, tell Person 3.

TO PUT IT ONLINE (free)
  Upload this folder to a GitHub repo, then go to share.streamlit.io,
  sign in with GitHub, pick the repo and app.py, and click Deploy.
