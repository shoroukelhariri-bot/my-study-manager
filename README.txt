MY STUDY MANAGER — QUICK START

1. Extract this folder.
2. Open the folder in Visual Studio Code.
3. Open Terminal > New Terminal.
4. (Recommended) Create a virtual environment:
   py -m venv .venv
   .venv\Scripts\activate
5. Install the app dependency:
   py -m pip install -r requirements.txt
6. Start the app:
   py -m streamlit run app.py

A browser tab will open with your study dashboard.
Your data is saved locally in study_data.json in this folder.

The six subjects are preloaded:
- Programming 1
- Physics
- Math
- English
- Computational Thinking
- Statistics

The exam period start is initially set to 20 December 2026 as an estimate.
Enter each subject's exact exam date when you receive it.
