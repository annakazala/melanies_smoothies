import streamlit as st
import snowflake.connector
import snowflake.snowpark

st.write("Streamlit:", st.__version__)
st.write("Snowflake Connector:", snowflake.connector.__version__)
st.write("Snowpark:", snowflake.snowpark.__version__)
