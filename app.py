"""PanRNA-PD v29.1 Interactive Scientific Web Dashboard (Streamlit)."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from panrna_pd import (
    PATHOGEN_PRESETS,
    simulate_within_host,
    simulate_two_strain_resistance,
    simulate_immunity_rebound,
    simulate_intracellular_ntp,
    compute_coinfection_rescue_grid,
    screen_single_smiles,
    infer_ensemble_pinn,
)

st.set_page_config(page_title="PanRNA-PD v29.1", layout="wide")
st.title("PanRNA-PD v29.1 — Translational Pan-+ssRNA PK–PD, QSAR & Conformal PD-PINN")
st.caption("Companion Open-Source Software | Science Translational Medicine Submission Package")

tabs = st.tabs([
    "1. Within-Host ODE",
    "2. Two-Strain Resistance",
    "3. Viral Rebound (PLATCOV)",
    "4. Intracellular NTP & Kp,uu",
    "5. Conformal PD-PINN",
    "6. Co-Infection & ECFP4 QSAR",
])

with tabs[0]:
    col1, col2 = st.columns([1, 2.2])
    with col1:
        pathogen = st.selectbox("Pathogen Regime", list(PATHOGEN_PRESETS.keys()))
        eps_daa = st.slider("DAA Efficacy (ε)", 0.0, 0.99, 0.70, 0.01)
        eta_hda = st.slider("Host HDA Efficacy (η)", 0.0, 0.95, 0.65, 0.01)
        t_start = st.slider("Treatment Start (days)", 0.5, 5.0, 1.0, 0.5)
    res = simulate_within_host(pathogen, eps_daa, eta_hda, t_start)
    with col2:
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Critical εc", f"{res['eps_c_pct']}%")
        k2.metric("Effective Reff", f"{res['R_eff']}")
        k3.metric("Δlog10 Vpeak", f"{res['delta_log10_Vpeak']}")
        k4.metric("Day-14 Cells Spared", f"{res['T_spared_pct']:.1f}%")
        fig, ax = plt.subplots(figsize=(7, 3.8))
        ax.plot(res["t"], res["log10_V_ctrl"], "--", color="#64748b", label="Untreated Control")
        ax.plot(res["t"], res["log10_V_tx"], color="#1f4e78", lw=2.2, label="Treated Regimen")
        ax.axvline(t_start, color="#dc2626", ls=":", label=f"Start Day {t_start}")
        ax.set_xlabel("Days Post-Infection"); ax.set_ylabel("log10 Viral Load (copies/mL)")
        ax.legend(); ax.grid(alpha=0.25)
        st.pyplot(fig)

with tabs[1]:
    col1, col2 = st.columns([1, 2.2])
    with col1:
        fold_shift = st.slider("Mutant EC50 Fold-Shift", 1.0, 100.0, 50.0, 5.0)
        eps_hda_r = st.slider("Orthogonal Host HDA (εHDA)", 0.0, 0.85, 0.65, 0.05)
        cmax_r = st.slider("Unbound Cmax,u (μM)", 0.2, 6.0, 2.5, 0.1)
    r2 = simulate_two_strain_resistance("Custom Regimen", cmax_u=cmax_r, fold_shift=fold_shift, eps_hda=eps_hda_r)
    with col2:
        m1, m2, m3 = st.columns(3)
        m1.metric("Peak WT (log10)", r2["Peak_log10_WT"])
        m2.metric("Peak Mutant (log10)", r2["Peak_log10_Mutant"])
        m3.metric("Suppressed (<4 log10)?", "Yes" if r2["Resistance_Suppressed"] else "No")
        fig, ax = plt.subplots(figsize=(7, 3.8))
        ax.plot(r2["t"], r2["log10_WT"], color="#2563eb", lw=2, label="Wild-Type (Vw)")
        ax.plot(r2["t"], r2["log10_Mutant"], color="#dc2626", lw=2, label="Resistant Mutant (Vm)")
        ax.axhline(4.0, color="#059669", ls="--", label="Suppression Threshold")
        ax.set_xlabel("Days"); ax.set_ylabel("log10 Viral Load"); ax.legend(); ax.grid(alpha=0.25)
        st.pyplot(fig)

with tabs[2]:
    col1, col2 = st.columns([1, 2.2])
    with col1:
        t_half = st.slider("Terminal Half-Life t1/2 (h)", 4.0, 48.0, 42.0, 2.0)
        dur = st.slider("Treatment Duration (days)", 3.0, 10.0, 5.0, 1.0)
        t_st = st.slider("Initiation Day", 0.5, 4.0, 1.0, 0.5)
    r3 = simulate_immunity_rebound("Custom", t_half_h=t_half, dur=dur, t_start=t_st)
    with col2:
        c1, c2, c3 = st.columns(3)
        c1.metric("Post-Tx Peak (log10)", r3["PostTx_Peak_log10"])
        c2.metric("Adaptive Immunity EoT", r3["Adaptive_Immunity_EoT"])
        c3.metric("Rebound (>=1 log10)?", "Yes" if r3["Rebound_Event_gt1log"] else "No")
        fig, ax = plt.subplots(figsize=(7, 3.8))
        ax.plot(r3["t"], r3["log10_V"], color="#1f4e78", lw=2, label="log10 V(t)")
        ax2 = ax.twinx()
        ax2.plot(r3["t"], r3["Adaptive_A"], "--", color="#059669", label="Adaptive Immunity A(t)")
        ax.set_xlabel("Days"); ax.set_ylabel("log10 Viral Load"); ax2.set_ylabel("Adaptive Immunity A(t)")
        ax.grid(alpha=0.25)
        st.pyplot(fig)

with tabs[3]:
    col1, col2 = st.columns([1, 2.2])
    with col1:
        k_puu = st.slider("Tissue Unbound Partition Kp,uu", 0.05, 1.50, 0.85, 0.05)
        t_half_p = st.slider("Plasma t1/2 (h)", 0.5, 24.0, 1.0, 0.5)
        t_half_ntp = st.slider("Intracellular NTP t1/2 (h)", 4.0, 48.0, 35.0, 1.0)
    r4 = simulate_intracellular_ntp(k_puu=k_puu, t_half_p_h=t_half_p, t_half_ntp_h=t_half_ntp)
    with col2:
        n1, n2, n3 = st.columns(3)
        n1.metric("Plasma Mean Eff (%)", f"{r4['Plasma_Mean_Eff_Pct']}%")
        n2.metric("Intracellular NTP Eff (%)", f"{r4['NTP_Mean_Eff_Pct']}%")
        n3.metric("NTP MSW Lockout (fT>εc)", f"{r4['NTP_fT_gt_ec_Pct']}%")
        fig, ax = plt.subplots(figsize=(7, 3.8))
        ax.plot(r4["t_h"], r4["eps_plasma_pct"], "--", color="#94a3b8", label="Plasma-Only PK")
        ax.plot(r4["t_h"], r4["eps_ntp_pct"], color="#0f766e", lw=2, label="Intracellular NTP + Kp,uu")
        ax.axhline(87.5, color="#dc2626", ls=":", label="εc = 87.5%")
        ax.set_xlabel("Hours"); ax.set_ylabel("Efficacy (%)"); ax.legend(); ax.grid(alpha=0.25)
        st.pyplot(fig)

with tabs[4]:
    st.subheader("5-Member PyTorch Deep Ensemble Inverse PD-PINN (Bedside Inference)")
    swab_str = st.text_input("Enter 4 log10 viral loads (Days 1, 3, 5, 7)", "5.6, 8.0, 6.2, 3.4")
    if st.button("Run Conformal PD-PINN"):
        vals = [float(x.strip()) for x in swab_str.split(",")]
        out_p = infer_ensemble_pinn([1.0, 3.0, 5.0, 7.0], vals)
        st.json(out_p)

with tabs[5]:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Tier 1 Bemis–Murcko ECFP4 SMILES Screener")
        smi = st.text_input("Canonical SMILES", "CC(C)C(=O)OCC1C(O)C(O)C(C#N)(O1)C2=CC=C3N2N=CN=C3N")
        if st.button("Predict Pan-+ssRNA Activity"):
            st.json(screen_single_smiles(smi))
    with col_b:
        st.subheader("2D Syndemic Co-Infection Rescue Grid (625 Regimes)")
        grid_df = compute_coinfection_rescue_grid()
        st.dataframe(grid_df["Rescue_Zone"].value_counts(normalize=True).mul(100).round(1).rename("Coverage (%)"))
