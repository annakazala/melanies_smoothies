import streamlit as st
from snowflake.snowpark.functions import col
from cryptography.hazmat.primitives import serialization

# Odczyt zaszyfrowanego klucza prywatnego
private_key = serialization.load_pem_private_key(
    st.secrets["connections"]["snowflake"]["private_key"].encode(),
    password=st.secrets["connections"]["snowflake"]["private_key_passphrase"].encode()
)

# Konwersja klucza do formatu DER
private_key_der = private_key.private_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)

# Połączenie ze Snowflake
conn = st.connection(
    "snowflake",
    private_key=private_key_der
)

session = conn.session()

# Interfejs aplikacji
st.title(":cup_with_straw: Customize Your Smoothie :cup_with_straw:")

st.write("Choose the fruits you want in your custom Smoothie!")

name_on_order = st.text_input("Name on Smoothie:")

st.write("The name on your Smoothie will be:", name_on_order)

# Pobranie listy owoców
my_dataframe = (
    session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
    .select(col("FRUIT_NAME"))
    .to_pandas()
)

ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    my_dataframe["FRUIT_NAME"].tolist(),
    max_selections=5
)

# Składanie zamówienia
if ingredients_list:

    ingredients_string = " ".join(ingredients_list)

    time_to_insert = st.button("Submit Order")

    if time_to_insert:

        if not name_on_order.strip():
            st.warning("Please enter your name.")
        else:
            session.sql(
                """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                (INGREDIENTS, NAME_ON_ORDER)
                VALUES (?, ?)
                """,
                params=[ingredients_string, name_on_order]
            ).collect()

            st.success(
                "Your Smoothie is ordered, " + name_on_order + "!",
                icon="✅"
            )
