
import streamlit as st
import requests
import plotly.graph_objects as go

st.set_page_config(
    page_title="Track Map Explorer | F1 NEXUS",
    page_icon="🏁",
    layout="wide"
)

DATA_URL = (
    "https://raw.githubusercontent.com/"
    "bacinger/f1-circuits/master/f1-circuits.geojson"
)


@st.cache_data(ttl=86400)
def load_circuits():
    response = requests.get(DATA_URL, timeout=20)
    response.raise_for_status()
    return response.json()


st.title("🏁 F1 Track Map Explorer")
st.caption("Explore Formula 1 circuit layouts")
st.divider()

try:
    with st.spinner("Loading circuit database..."):
        geojson = load_circuits()

    features = geojson.get("features", [])

    circuits = {}

    for feature in features:
        properties = feature.get("properties", {})
        geometry = feature.get("geometry", {})

        name = properties.get("Name", "Unknown Circuit")
        location = properties.get("Location", "Unknown")
        coordinates = geometry.get("coordinates", [])

        if coordinates:
            label = f"{name} — {location}"
            circuits[label] = feature

    if not circuits:
        st.warning("No circuit layouts were found.")
    else:
        st.success(f"{len(circuits)} circuit layouts available.")

        selected = st.selectbox(
            "Select Formula 1 Circuit",
            list(circuits.keys())
        )

        feature = circuits[selected]
        geometry = feature["geometry"]
        coordinates = geometry["coordinates"]

        fig = go.Figure()

        if geometry["type"] == "LineString":
            x = [point[0] for point in coordinates]
            y = [point[1] for point in coordinates]

            fig.add_trace(go.Scatter(
                x=x,
                y=y,
                mode="lines",
                line=dict(color="#00E5FF", width=5),
                name="Circuit Layout"
            ))

        elif geometry["type"] == "MultiLineString":
            for line in coordinates:
                x = [point[0] for point in line]
                y = [point[1] for point in line]

                fig.add_trace(go.Scatter(
                    x=x,
                    y=y,
                    mode="lines",
                    line=dict(color="#00E5FF", width=5),
                    showlegend=False
                ))

        fig.update_layout(
            title=selected,
            template="plotly_dark",
            height=650,
            xaxis=dict(visible=False),
            yaxis=dict(
                visible=False,
                scaleanchor="x",
                scaleratio=1
            ),
            margin=dict(l=20, r=20, t=60, b=20)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Circuit geometry: bacinger/f1-circuits "
            "| Unofficial community dataset | MIT License"
        )

except requests.exceptions.RequestException as e:
    st.error(f"Could not download circuit data: {e}")

except Exception as e:
    st.error(f"Something went wrong: {e}")
