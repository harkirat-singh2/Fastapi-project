import streamlit as st
import streamlit.components.v1 as components
import requests
import pandas as pd
from typing import Optional

# Streamlit page configuration
st.set_page_config(page_title="Patient Record System", layout="wide", initial_sidebar_state="expanded")

# Custom HTML with Tailwind CSS for dark theme
st.markdown("""
    <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
    <style>
        body {
            background-color: #1F2937;
            color: #F3F4F6;
        }
        .stTextInput > div > div > input, .stNumberInput > div > div > input, .stSelectbox > div > div > select {
            background-color: #374151;
            color: #F3F4F6;
            border: 1px solid #4B5563;
            border-radius: 0.375rem;
        }
        .stButton > button {
            background-color: #1E40AF;
            color: #F3F4F6;
            border-radius: 0.375rem;
            padding: 0.5rem 1rem;
            transition: background-color 0.3s ease;
        }
        .stButton > button:hover {
            background-color: #1E3A8A;
        }
        .stSidebar {
            background-color: #111827;
        }
        .stAlert {
            background-color: #374151;
            color: #F3F4F6;
            border: 1px solid #4B5563;
            border-radius: 0.375rem;
        }
        .stDataFrame {
            background-color: #374151;
            color: #F3F4F6;
        }
    </style>
""", unsafe_allow_html=True)

# API base URL
API_URL = "http://localhost:8000"

def fetch_patients():
    try:
        with st.spinner("Loading patients..."):
            response = requests.get(f"{API_URL}/view")
            response.raise_for_status()
            patients = response.json()
            return [
                {
                    "ID": patient_id,
                    **patient_data
                } for patient_id, patient_data in patients.items()
            ]
    except requests.RequestException as e:
        st.error(f"Error fetching patients: {e}")
        return []

def create_patient(patient_data: dict):
    try:
        with st.spinner("Creating patient..."):
            response = requests.post(f"{API_URL}/create", json=patient_data)
            response.raise_for_status()
            st.success(response.json().get("message", "Patient created successfully"))
            return True
    except requests.RequestException as e:
        st.error(f"Error creating patient: {e}")
        return False

def update_patient(patient_id: str, patient_data: dict):
    try:
        with st.spinner("Updating patient..."):
            response = requests.put(f"{API_URL}/edit/{patient_id}", json=patient_data)
            response.raise_for_status()
            st.success(response.json().get("message", "Patient updated successfully"))
    except requests.RequestException as e:
        st.error(f"Error updating patient: {e}")

def delete_patient(patient_id: str):
    try:
        with st.spinner("Deleting patient..."):
            response = requests.delete(f"{API_URL}/delete/{patient_id}")
            response.raise_for_status()
            st.success(response.json().get("message", "Patient deleted successfully"))
    except requests.RequestException as e:
        st.error(f"Error deleting patient: {e}")

def main():
    st.markdown('<h1 class="text-3xl font-bold text-gray-100 mb-6">Patient Record System</h1>', unsafe_allow_html=True)

    # Sidebar for navigation
    st.sidebar.markdown('<h2 class="text-xl font-semibold text-gray-100">Navigation</h2>', unsafe_allow_html=True)
    page = st.sidebar.selectbox("Choose an action", ["View Patients", "Add Patient", "Edit Patient", "Delete Patient"], 
                               format_func=lambda x: x.replace("_", " "), 
                               key="nav_select", 
                               help="Select an action to perform")

    if page == "View Patients":
        st.markdown('<h2 class="text-2xl font-semibold text-gray-100 mb-4">All Patients</h2>', unsafe_allow_html=True)
        patients = fetch_patients()
        if patients:
            df = pd.DataFrame(patients)
            # ensure BMI column exists; compute from height/weight if missing and coerce to numeric
            try:
                if 'bmi' not in df.columns:
                    if 'height' in df.columns and 'weight' in df.columns:
                        heights = pd.to_numeric(df['height'], errors='coerce')
                        weights = pd.to_numeric(df['weight'], errors='coerce')
                        df['bmi'] = (weights / (heights ** 2)).round(2)
                else:
                    df['bmi'] = pd.to_numeric(df['bmi'], errors='coerce')

                # compute verdict client-side from bmi
                def _verdict(b):
                    try:
                        if pd.isna(b):
                            return ""
                        if b < 18.5:
                            return 'Underweight'
                        elif b <= 24.9:
                            return 'Normal'
                        elif b <= 29.9:
                            return 'Overweight'
                        else:
                            return 'Obese'
                    except Exception:
                        return ""

                # Prefer stored verdict if present, otherwise compute from bmi
                if 'verdict' in df.columns:
                    # normalize stored verdict to string and fillna with computed
                    df['verdict'] = df['verdict'].astype(str).fillna(df['bmi'].apply(_verdict))
                else:
                    df['verdict'] = df['bmi'].apply(_verdict)
            except Exception:
                pass
            st.dataframe(df, use_container_width=True)
            # Add a simple delete control: select patient ID and delete
            ids = [row['ID'] for row in patients]
            sel = st.selectbox("Select patient to remove", options=[""] + ids, key="view_delete_select")
            if sel:
                if st.button("Delete selected patient", key="view_delete_btn"):
                    # perform delete then re-fetch and re-render the table immediately
                    delete_patient(sel)
                    st.success(f"Deleted patient {sel}")
                    # re-fetch patients and update the table display in-place
                    patients = fetch_patients()
                    if patients:
                        df = pd.DataFrame(patients)
                        try:
                            if 'bmi' not in df.columns:
                                if 'height' in df.columns and 'weight' in df.columns:
                                    heights = pd.to_numeric(df['height'], errors='coerce')
                                    weights = pd.to_numeric(df['weight'], errors='coerce')
                                    df['bmi'] = (weights / (heights ** 2)).round(2)
                            else:
                                df['bmi'] = pd.to_numeric(df['bmi'], errors='coerce')

                            def _verdict(b):
                                try:
                                    if pd.isna(b):
                                        return ""
                                    if b < 18.5:
                                        return 'Underweight'
                                    elif b <= 24.9:
                                        return 'Normal'
                                    elif b <= 29.9:
                                        return 'Overweight'
                                    else:
                                        return 'Obese'
                                except Exception:
                                    return ""

                            if 'verdict' in df.columns:
                                df['verdict'] = df['verdict'].astype(str).fillna(df['bmi'].apply(_verdict))
                            else:
                                df['verdict'] = df['bmi'].apply(_verdict)
                        except Exception:
                            pass
                        st.dataframe(df, use_container_width=True)
                    else:
                        st.info("No patients found.")
        else:
            st.info("No patients found.")

    elif page == "Add Patient":
        st.markdown('<h2 class="text-2xl font-semibold text-gray-100 mb-4">Add New Patient</h2>', unsafe_allow_html=True)

        # Inputs placed outside a form so BMI and verdict update immediately when height/weight change
        col1, col2 = st.columns([1, 1])
        with col1:
            patient_id = st.text_input("Patient ID", key="add_patient_id", placeholder="e.g., P001")
            name = st.text_input("Name", key="add_patient_name", placeholder="e.g., Rahul")
            city = st.text_input("City", key="add_patient_city", placeholder="e.g., Delhi")
        with col2:
            age = st.number_input("Age", min_value=1, max_value=120, step=1, key="add_patient_age")
            gender = st.selectbox("Gender", options=["male", "female", "other"], key="add_patient_gender")
            height = st.number_input("Height (meters)", min_value=0.1, max_value=10.5, step=0.01, format="%.2f", key="add_patient_height")
            weight = st.number_input("Weight (kg)", min_value=0.1, max_value=200.0, step=0.1, format="%.1f", key="add_patient_weight")

        # Live BMI calculation
        bmi = None
        try:
            if height and weight:
                bmi = round(weight / (height ** 2), 2)
        except Exception:
            bmi = None

        mcol1, mcol2 = st.columns([1, 1])
        with mcol1:
            if bmi is not None:
                st.metric("BMI", f"{bmi}")
            else:
                st.write("BMI: —")
        with mcol2:
            # verdict intentionally not displayed (not persisted). Compute client-side if you need it.
            st.write("")

        # Add button triggers create_patient via callback; callback will reset session_state to avoid
        # modifying session_state after widgets have been instantiated in the same run.
        def _handle_add(pid, nm, ct, ag, gn, ht, wt):
            if not pid:
                st.error("Patient ID is required.")
                return
            patient_data = {
                "id": pid,
                "name": nm,
                "city": ct,
                "age": ag,
                "gender": gn,
                "height": ht,
                "weight": wt
            }
            success = create_patient(patient_data)
            if success:
                # reset inputs for next entry
                st.session_state["add_patient_id"] = ""
                st.session_state["add_patient_name"] = ""
                st.session_state["add_patient_city"] = ""
                st.session_state["add_patient_age"] = 1
                st.session_state["add_patient_gender"] = "male"
                st.session_state["add_patient_height"] = 1.0
                st.session_state["add_patient_weight"] = 1.0

        st.button("Add Patient", type="primary", on_click=_handle_add, args=(patient_id, name, city, age, gender, height, weight))

    elif page == "Edit Patient":
        st.markdown('<h2 class="text-2xl font-semibold text-gray-100 mb-4">Edit Patient</h2>', unsafe_allow_html=True)
        patient_id = st.text_input("Enter Patient ID to Edit", placeholder="e.g., P001")
        if patient_id:
            try:
                response = requests.get(f"{API_URL}/view/{patient_id}")
                response.raise_for_status()
                patient_data = response.json()
                # Use reactive inputs (not inside a form) so BMI and verdict update as values change
                col1, col2 = st.columns([1, 1])
                with col1:
                    name = st.text_input("Name", value=patient_data.get("name", ""), key=f"edit_name_{patient_id}")
                    city = st.text_input("City", value=patient_data.get("city", ""), key=f"edit_city_{patient_id}")
                    age = st.number_input("Age", min_value=1, max_value=120, step=1, value=patient_data.get("age", 1), key=f"edit_age_{patient_id}")
                with col2:
                    gender_default = patient_data.get("gender", "male")
                    # ensure index exists
                    gender = st.selectbox("Gender", options=["male", "female", "other"], index=["male", "female", "other"].index(gender_default) if gender_default in ["male","female","other"] else 0, key=f"edit_gender_{patient_id}")
                    # Coerce stored values to numeric for number_input defaults
                    try:
                        h_def = float(patient_data.get("height", 1.0))
                    except Exception:
                        h_def = 1.0
                    try:
                        w_def = float(patient_data.get("weight", 1.0))
                    except Exception:
                        w_def = 1.0
                    height = st.number_input("Height (meters)", min_value=0.1, max_value=10.5, step=0.01, value=h_def, format="%.2f", key=f"edit_height_{patient_id}")
                    weight = st.number_input("Weight (kg)", min_value=0.1, max_value=200.0, step=0.1, value=w_def, format="%.1f", key=f"edit_weight_{patient_id}")

                # Live BMI for edit
                edit_bmi = None
                try:
                    if height and weight:
                        edit_bmi = round(weight / (height ** 2), 2)
                except Exception:
                    edit_bmi = None

                emcol1, emcol2 = st.columns([1, 1])
                with emcol1:
                    if edit_bmi is not None:
                        st.metric("BMI", f"{edit_bmi}")
                    else:
                        st.write("BMI: —")
                with emcol2:
                    # verdict intentionally not displayed here
                    st.write("")

                # Update button sends values to backend
                if st.button("Update Patient", type="primary", key=f"update_{patient_id}"):
                    update_data = {
                        "name": name,
                        "city": city,
                        "age": age,
                        "gender": gender,
                        "height": height,
                        "weight": weight
                    }
                    update_patient(patient_id, update_data)
            except requests.RequestException as e:
                st.error(f"Error fetching patient: {e}")

    elif page == "Delete Patient":
        st.markdown('<h2 class="text-2xl font-semibold text-gray-100 mb-4">Delete Patient</h2>', unsafe_allow_html=True)
        patient_id = st.text_input("Enter Patient ID to Delete", placeholder="e.g., P001")
        if st.button("Delete Patient", type="primary"):
            if patient_id:
                delete_patient(patient_id)
            else:
                st.error("Please enter a valid Patient ID")

if __name__ == "__main__":
    main()