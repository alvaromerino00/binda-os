import streamlit as st
from streamlit_gsheets import GSheetsConnection
import traceback

print("Attempting to connect...")
try:
    conn = st.connection("gsheets", type=GSheetsConnection)
    print("Connection object created:", conn)
    sheet_url = st.secrets.get("GSHEETS_URL", "")
    print("Sheet URL:", sheet_url)
    
    print("Attempting to read 'proyectos'...")
    df = conn.read(spreadsheet=sheet_url, worksheet='proyectos', ttl=10)
    print("Read successful! Row count:", len(df))
except Exception as e:
    print("An error occurred:")
    traceback.print_exc()
