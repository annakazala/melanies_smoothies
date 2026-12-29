import streamlit as st
from cryptography.hazmat.primitives import serialization

st.title("Snowflake Connection Test")

try:
    # Odczyt klucza prywatnego
    private_key = serialization.load_pem_private_key(
        st.secrets["connections"]["snowflake"]["private_key"].encode(),
        password=st.secrets["connections"]["snowflake"]["private_key_passphrase"].encode()
    )

    st.success("1. Klucz prywatny został odszyfrowany.")

    # Konwersja klucza
    private_key_der = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    st.success("2. Konwersja klucza zakończona.")

    # Połączenie
    conn = st.connection(
        "snowflake",
        private_key=private_key_der
    )

    session = conn.session()

    st.success("3. Połączenie ze Snowflake działa.")

    # Test zapytania
    result = session.sql(
        "SELECT CURRENT_USER(), CURRENT_ROLE()"
    ).collect()

    st.success("4. Zapytanie SQL wykonane poprawnie.")

except Exception as e:
    st.error(f"Błąd: {type(e).__name__}")
    st.error(str(e))
