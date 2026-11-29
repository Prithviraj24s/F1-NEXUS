
import streamlit as st


def apply_f1_style():

    st.markdown("""
    <style>

    /* ===== MAIN BACKGROUND ===== */
    .stApp {
        background:
            radial-gradient(
                circle at 80% 5%,
                rgba(0, 229, 255, 0.20),
                transparent 35%
            ),
            radial-gradient(
                circle at 10% 90%,
                rgba(255, 49, 85, 0.12),
                transparent 35%
            ),
            linear-gradient(
                135deg,
                #05070D,
                #101827,
                #080B12
            ) !important;
        color: #FFFFFF;
    }

    /* ===== SIDEBAR ===== */
    [data-testid="stSidebar"] {
        background: #080D18;
        border-right: 1px solid #00E5FF55;
    }

    /* ===== HEADINGS ===== */
    h1, h2, h3 {
        color: #FFFFFF !important;
        font-weight: 800 !important;
    }

    h1 {
        text-shadow:
            0 0 10px rgba(0,229,255,0.45),
            0 0 25px rgba(0,229,255,0.25);
    }

    
/* ===== FUTURISTIC METRIC CARDS ===== */

[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        rgba(20, 35, 55, 0.95),
        rgba(7, 13, 25, 0.98)
    );

    border: 1px solid rgba(0, 229, 255, 0.45);
    border-radius: 16px;

    padding: 22px;
    min-height: 125px;

    box-shadow:
        0 0 15px rgba(0, 229, 255, 0.12),
        inset 0 0 15px rgba(0, 229, 255, 0.04);

    transition: all 0.3s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);

    border-color: #00E5FF;

    box-shadow:
        0 0 25px rgba(0, 229, 255, 0.30),
        inset 0 0 15px rgba(0, 229, 255, 0.08);
}

[data-testid="stMetricLabel"] {
    color: #AAB8CC !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 2px;
}

[data-testid="stMetricValue"] {
    color: #00E5FF !important;
    font-size: 30px !important;
    font-weight: 900 !important;
    text-shadow: 0 0 12px rgba(0, 229, 255, 0.45);
}


    /* ===== BUTTONS ===== */
    .stButton > button {
        background: linear-gradient(
            90deg,
            #E10600,
            #FF3155
        );
        color: white;
        border: none;
        border-radius: 9px;
        font-weight: bold;
    }

    .stButton > button:hover {
        box-shadow: 0 0 20px rgba(255,49,85,0.6);
    }

    /* ===== SELECT BOX ===== */
    [data-baseweb="select"] > div {
        background: #111B2B;
        border: 1px solid #00E5FF66;
        border-radius: 8px;
    }

    /* ===== DATA TABLES ===== */
    [data-testid="stDataFrame"] {
        border: 1px solid #26364B;
        border-radius: 10px;
    }

    /* ===== DIVIDERS ===== */
    hr {
        border-color: #00E5FF44;
    }

    /* ===== RADIO NAVIGATION ===== */
    [data-testid="stSidebar"] [data-testid="stRadio"] {
        color: #FFFFFF;
    }

    </style>
    """, unsafe_allow_html=True)
