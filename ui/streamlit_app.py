import streamlit as st
import requests
import pandas as pd
st.title("SQL Agent")

if 'results' not in st.session_state:
	st.session_state['results'] = None
if 'data_frame' not in st.session_state:
	st.session_state['data_frame'] = pd.DataFrame()
with st.form("Ask"):
	question = st.text_input("Ask a question")
	submitted = st.form_submit_button("ASk")

print("script ran, submitted =", submitted)

if submitted:
	with st.spinner("Thinking..."):
		r = requests.post(
			"http://localhost:8000/ask",
			json={"question": question},
			timeout=120
		)
		st.session_state['results'] = r.json()
		columns = st.session_state['results']['columns']
		rows = st.session_state['results']['rows']
		df = pd.DataFrame(rows, columns=columns)
		st.session_state['data_frame'] = df
if st.session_state['results']:
	st.write(f"Answer {st.session_state['results']}")
	st.code(st.session_state['results']['sql'], language="sql")
	st.dataframe(st.session_state['data_frame'])

