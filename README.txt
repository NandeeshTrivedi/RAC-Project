NH3-H2O Absorption Refrigeration GUI

1. Keep all Python files in this same project folder.
2. Open Anaconda Prompt.
3. Change to this folder, for example:
   cd /d E:\Extra\Honours\ME732\NH3_H2O_RAC_GUI
4. Install dependencies:
   pip install -r requirements.txt
5. Run:
   streamlit run app.py

Important:
- The first five property/correlation modules retain the supplied calculation functions.
- Cycle.py, Mass_Balance.py, Thermodynamic_Enthalpies.py and Energies_COP.py
  have been adapted to pass operating conditions through the calculation chain.
- This is GUI integration, not independent validation of the thermodynamic model.
- State 2 and state 9 temperatures are not calculated by the current model.
- The solution density and SHX effectiveness are engineering/model inputs.
