# Import python packages
import streamlit as st
from snowflake.snowpark.functions import col
from cryptography.hazmat.primitives import serialization
import requests
import pandas as pd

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

st.cache_resource.clear()

# Połączenie ze Snowflake
config = st.secrets["connections"]["snowflake"]

try:
    conn = st.connection(
    "smoothie_test",
    type="snowflake",
    account=st.secrets["connections"]["snowflake"]["account"],
    user=st.secrets["connections"]["snowflake"]["user"],
    private_key=private_key_der,
    warehouse=st.secrets["connections"]["snowflake"]["warehouse"],
    database=st.secrets["connections"]["snowflake"]["database"],
    schema=st.secrets["connections"]["snowflake"]["schema"],
    role=st.secrets["connections"]["snowflake"]["role"]
)
    #st.success("Obiekt połączenia utworzony")

    session = conn.session()
    #st.success("Sesja Snowflake utworzona")

    result = session.sql(
        "SELECT CURRENT_USER(), CURRENT_ROLE()"
    ).collect()

    #st.write(result)

except Exception as e:
    st.error(f"{type(e).__name__}: {e}")

# Write directly to the app
st.title(f":cup_with_straw: Customize Your Smoothie :cup_with_straw: ")
st.write(
  """Chose the fruits you want in your custom Smoothie!
  """)

name_on_order = st.text_input('Name on Smoothie:')
st.write('The name on your Smoothie will be: ', name_on_order)

my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'),col('SEARCH_ON'))
#st.dataframe(data=my_dataframe, width="content")
#st.stop()

#Convert the Snowpark Dataframe to a Pandas Dataframe so we can use the LOC function
pd_df=my_dataframe.to_pandas()
#st.dataframe(pd_df)
#st.stop()

ingredients_list = st.multiselect(
    'Choose up to 5 ingredients:'
    , my_dataframe
    , max_selections=5
)

if ingredients_list:
    ingredients_string = ''

    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + " "

        search_on=pd_df.loc[pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'].iloc[0]
        st.write('The search value for ', fruit_chosen,' is ', search_on, '.')
        
        st.subheader(fruit_chosen + ' Nutrition Information')
        smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/watermelon" + fruit_chosen)
        sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width=True)
        
    #st.text(ingredients_string)

    
    my_insert_stmt = """ insert into smoothies.public.orders(ingredients, name_on_order)
                    values ('""" + ingredients_string + """','"""+name_on_order + """')"""

    #st.text(my_insert_stmt)
    time_to_insert = st.button('Submit Order')

    if time_to_insert:
        session.sql(my_insert_stmt).collect()

        st.success('Your Smoothie is ordered, '+name_on_order + '!', icon="✅")
