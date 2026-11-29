# PanRNA-PD v29.1

Companion open-source software for *"Physics-informed PK–PD modeling defines tissue exposure and resistance thresholds for oral pan-+ssRNA antiviral therapy"* (University of Peshawar & CECOS University, Peshawar, Pakistan).

## Modules Included
1. **Within-Host Target-Cell-Limited Eclipse ODE** (`panrna_pd.ode_models.simulate_within_host`) — SARS-CoV-2, Primary DENV, Secondary ADE DENV, and Poliovirus.
2. **Two-Strain Resistance Evolution ODE** (`simulate_two_strain_resistance`) — Wild-type + drug-resistant mutant evolution under DAA monotherapy vs. orthogonal DAA+HDA combinations.
3. **Innate/Adaptive Immunity & Viral Rebound ODE** (`simulate_immunity_rebound`) — IFN-refractory + adaptive immunity rebound dynamics benchmarked on PLATCOV.
4. **Intracellular Prodrug NTP Activation & Tissue $K_{p,uu}$** (`simulate_intracellular_ntp`) — Plasma vs. intracellular triphosphate efficacy across airway, hepatic, and CNS compartments.
5. **2D Syndemic Co-Infection Rescue Grid** (`compute_coinfection_rescue_grid`) — 625-point SARS-CoV-2 + ADE dengue sensitivity map.
6. **Bemis–Murcko Scaffold-Split Morgan ECFP4 QSAR** (`panrna_pd.qsar`) — Leakage-free 5-fold out-of-scaffold benchmark (ROC-AUC = 0.816) and single-SMILES screener.
7. **Conformal Deep Ensemble Inverse PD-PINN** (`panrna_pd.pinn`) — 5-member PyTorch ensemble with LOO Split-Conformal 95% prediction intervals from sparse swabs.

## Quickstart (Python >= 3.11)
```bash
pip install -e .
python -m unittest discover -s tests -v
panrna-pd reproduce
streamlit run app.py
```

## Docker
```bash
docker build -t panrna-pd:29.1 .
docker run -p 8501:8501 panrna-pd:29.1
```
