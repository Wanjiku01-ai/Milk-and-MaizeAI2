import streamlit as st
import pandas as pd
import plotly.express as px
import os

# APPLICATION CONFIGURATION
st.set_page_config(
    page_title="Milk and MaizeAI",
    page_icon="🌽",
    layout="wide"
)

# DATA FILES
FARMERS_FILE = "farmers.csv"
MILK_FILE = "milk_records.csv"

# CREATE DATA FILES IF THEY DO NOT EXIST
if not os.path.exists(FARMERS_FILE):
    pd.DataFrame(
        columns=["Farmer ID", "Name", "Location"]
    ).to_csv(FARMERS_FILE, index=False)

if not os.path.exists(MILK_FILE):
    pd.DataFrame(
        columns=["Farmer ID", "Date", "Litres"]
    ).to_csv(MILK_FILE, index=False)

# LOAD DATA
farmers = pd.read_csv(FARMERS_FILE)
milk = pd.read_csv(MILK_FILE)

# TITLE
st.title("🥛 Milk and MaizeAI")
st.subheader("AI-Based Agricultural Prediction System")

st.write(
    "A simple agricultural platform for recording "
    "milk production and analysing maize market prices."
)

# DASHBOARD STATISTICS
col1, col2, col3 = st.columns(3)

col1.metric("Registered Farmers", len(farmers))

col2.metric(
    "Total Milk Recorded",
    f"{milk['Litres'].sum():,.1f} L"
)

col3.metric(
    "Milk Records",
    len(milk)
)

st.divider()

# NAVIGATION
tab1, tab2, tab3, tab4 = st.tabs([
    "🏠 Dashboard",
    "👨‍🌾 Register Farmer",
    "🥛 Record Milk",
    "🌽 Maize Prices"
])


# DASHBOARD
with tab1:

    st.header("Milk Production Overview")

    if not milk.empty:

        milk["Date"] = pd.to_datetime(milk["Date"])

        daily_milk = (
            milk.groupby("Date")["Litres"]
            .sum()
            .reset_index()
        )

        fig = px.line(
            daily_milk,
            x="Date",
            y="Litres",
            markers=True,
            title="Daily Milk Production"
        )

        st.plotly_chart(fig, width='stretch')

        st.subheader("Recent Milk Records")
        st.dataframe(milk.tail(10), width='stretch')

    else:
        st.info("No milk records available yet. Record milk to see your chart.")

    st.subheader("Registered Farmers")

    if not farmers.empty:
        st.dataframe(farmers, width='stretch')
    else:
        st.info("No farmers registered yet.")

# FARMER REGISTRATION
with tab2:

    st.header("Register a Farmer")

    with st.form("farmer_form"):

        name = st.text_input("Farmer's Full Name")
        location = st.text_input("Farmer's Location")

        submitted = st.form_submit_button("Register Farmer")

        if submitted:

            if name.strip() and location.strip():

                farmers = pd.read_csv(FARMERS_FILE)

                farmer_id = f"F{len(farmers) + 1:03d}"

                new_farmer = pd.DataFrame([{
                    "Farmer ID": farmer_id,
                    "Name": name.strip(),
                    "Location": location.strip()
                }])

                farmers = pd.concat(
                    [farmers, new_farmer],
                    ignore_index=True
                )

                farmers.to_csv(FARMERS_FILE, index=False)

                st.success(
                    f"Farmer registered successfully! ID: {farmer_id}"
                )

                st.rerun()

            else:
                st.error("Please enter the farmer's name and location.")

# MILK RECORDING
with tab3:

    st.header("Record Daily Milk Production")

    farmers = pd.read_csv(FARMERS_FILE)

    if not farmers.empty:

        farmer_ids = farmers["Farmer ID"].tolist()

        farmer_id = st.selectbox(
            "Select Farmer",
            farmer_ids,
            format_func=lambda x: (
                farmers.loc[
                    farmers["Farmer ID"] == x, "Name"
                ].iloc[0]
            )
        )

        record_date = st.date_input("Recording Date")

        litres = st.number_input(
            "Milk Produced (Litres)",
            min_value=0.1,
            step=0.5
        )

        if st.button("Save Milk Record"):

            milk = pd.read_csv(MILK_FILE)

            new_record = pd.DataFrame([{
                "Farmer ID": farmer_id,
                "Date": str(record_date),
                "Litres": litres
            }])

            milk = pd.concat(
                [milk, new_record],
                ignore_index=True
            )

            milk.to_csv(MILK_FILE, index=False)

            st.success("Milk production record saved successfully!")

            st.rerun()

    else:
        st.warning("Please register a farmer before recording milk.")

# MAIZE PRICE ANALYSIS
with tab4:

    st.header("Maize Market Price Analysis")

    maize = pd.read_csv("maize_prices.csv")

    maize["Date"] = pd.to_datetime(maize["Date"])

    st.subheader("Maize Prices by Market")

    fig = px.line(
        maize,
        x="Date",
        y="Price",
        color="Market",
        markers=True,
        title="Maize Price Trends"
    )

    st.plotly_chart(fig, width='stretch')

    st.subheader("Latest Market Prices")

    latest = (
        maize.sort_values("Date")
        .groupby("Market")
        .tail(1)
    )

    st.dataframe(latest, width='stretch')

    best_market = latest.loc[
        latest["Price"].idxmax()
    ]

    st.success(
        f"Highest estimated selling price: "
        f"{best_market['Market']} - "
        f"KSh {best_market['Price']:,.0f}"
    )
