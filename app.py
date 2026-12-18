import sys

import pandas as pd
import streamlit as st


# Configure the application
st.set_page_config(
    page_title="TDM Helper",
    page_icon="💊",
    layout="wide"
)


# Application heading
st.title("TDM Helper")

st.caption(
    "AI-Assisted Therapeutic Drug Monitoring "
    "and Dose Support System"
)


# Important educational notice
st.warning(
    "Educational hackathon prototype. "
    "Use fictional patient information only. "
    "This application is not a prescribing system."
)


# Environment verification section
st.header("Development Environment Check")

st.write(
    "Welcome to TDM Helper! "
    "This is our initial application setup."
)


# Display installed software versions
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Python",
        sys.version.split()[0]
    )

with col2:
    st.metric(
        "Streamlit",
        st.__version__
    )

with col3:
    st.metric(
        "Pandas",
        pd.__version__
    )


st.divider()


# Demonstration of data handling
st.subheader("Basic Data Test")

if st.button("Check Data Handling"):

    demo_data = pd.DataFrame({
        "Component": [
            "Python",
            "Streamlit",
            "Pandas",
            "Digoxin Calculation Engine",
        ],
        "Status": [
            "Available",
            "Available",
            "Available",
            "Not implemented yet",
        ],
    })

    st.success(
        "Basic data handling is working!"
    )

    st.dataframe(
        demo_data,
        use_container_width=True
    )


st.divider()


st.info(
    "The medical calculation engine is not active yet. "
    "Digoxin functionality will be developed only "
    "after clinical methods have been researched "
    "and reviewed."
)


st.caption(
    "TDM Helper | Stage 2 Environment Verification"
)