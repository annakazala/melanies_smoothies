
import streamlit as st
import snowflake.connector
from cryptography.hazmat.primitives import serialization

st.title("Snowflake Connection Test")

try:
    # 1. Odczyt i odszyfrowanie klucza prywatnego
    private_key = serialization.load_pem_private_key(
        st.secrets["connections"]["snowflake"]["private_key"].encode("utf-8"),
        password=st.secrets["connections"]["snowflake"]["private_key_passphrase"].encode("utf-8")
    )

    st.success("1. Klucz prywatny został odszyfrowany.")

    # 2. Konwersja do DER
    private_key_der = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    st.success("2. Konwersja klucza zakończona.")

    # 3. Bezpośrednie połączenie ze Snowflake
    conn = snowflake.connector.connect(
        account=st.secrets["connections"]["snowflake"]["account"],
        user=st.secrets["connections"]["snowflake"]["user"],
        private_key=private_key_der,
        warehouse=st.secrets["connections"]["snowflake"]["warehouse"],
        database=st.secrets["connections"]["snowflake"]["database"],
        schema=st.secrets["connections"]["snowflake"]["schema"],
        role=st.secrets["connections"]["snowflake"]["role"]
    )

    st.success("3. Połączenie ze Snowflake działa.")

    # 4. Test zapytania
    cursor = conn.cursor()

    cursor.execute("""
        SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_WAREHOUSE()
    """)

    result = cursor.fetchone()

    st.success("4. Zapytanie SQL wykonane poprawnie.")
    st.write("Użytkownik:", result[0])
    st.write("Rola:", result[1])
    st.write("Warehouse:", result[2])

    cursor.close()
    conn.close()

except Exception as e:
    st.error(f"Błąd: {type(e).__name__}")
    st.error(str(e))
