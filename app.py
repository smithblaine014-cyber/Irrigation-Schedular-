import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.title("Irrigation Scheduling App")

# ==============================
# FILE UPLOAD
# ==============================
uploaded_file = st.file_uploader("Upload your AWDN CSV file", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    st.write("### Raw Data")
    st.dataframe(df.head())

    # ==============================
    # DATA PROCESSING
    # ==============================
    df["DOY"] = range(1, len(df) + 1)
    df["TAVG"] = (df["Temperature_High_F"] + df["Temperature_Low_F"]) / 2

    df["cum_P"] = df["Precipitation_inches"].cumsum()
    df["cum_ET"] = df["ET_inches"].cumsum()

    # ==============================
    # IRRIGATION MODEL
    # ==============================
    df["I"] = 0.0
    df["cum_P_and_I"] = 0.0

    for i in range(len(df)):
        if 5 <= df.loc[i, "Month"] <= 10:
            if df.loc[i, "cum_ET"] >= df.loc[i, "cum_P_and_I"] + 1:
                df.loc[i, "I"] = 1.0

        if i == 0:
            df.loc[i, "cum_P_and_I"] = df.loc[i, "Precipitation_inches"] + df.loc[i, "I"]
        else:
            df.loc[i, "cum_P_and_I"] = (
                df.loc[i-1, "cum_P_and_I"]
                + df.loc[i, "Precipitation_inches"]
                + df.loc[i, "I"]
            )

    st.write("### Total Irrigation Applied (inches):")
    st.write(df["I"].sum())

    # ==============================
    # PLOTS
    # ==============================

    # Figure: Temperature
    fig1, ax1 = plt.subplots()
    ax1.plot(df["DOY"], df["TAVG"])
    ax1.set_title("Average Temperature")
    st.pyplot(fig1)

    # Figure: Precipitation vs ET
    fig2, ax2 = plt.subplots()
    ax2.plot(df["DOY"], df["cum_ET"], label="Cumulative ET")
    ax2.plot(df["DOY"], df["cum_P_and_I"], label="Cumulative P + I")
    ax2.legend()
    ax2.set_title("Water Balance")
    st.pyplot(fig2)

    # Optional: show full dataframe
    if st.checkbox("Show full processed data"):
        st.dataframe(df)
