import streamlit as st

st.set_page_config(
    page_title="SmartCart",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 SmartCart")
st.subheader("AI-Powered Customer Segmentation and Analytics")

st.markdown("""
Welcome to SmartCart!

An intelligent customer analytics platform that helps businesses
understand customer behaviour, identify customer segments,
and make data-driven marketing decisions.
""")

st.divider()

st.header("Platform Features")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("📊 Customer Analytics")
    st.write("Explore customer segments and spending behaviour.")

with col2:
    st.subheader("🤖 Customer Prediction")
    st.write("Predict the segment of new customers using ML.")

with col3:
    st.subheader("💡 Business Recommendations")
    st.write("Discover marketing strategies for each segment.")

st.divider()

st.info(
    "Select a page from the sidebar to explore SmartCart features."
)