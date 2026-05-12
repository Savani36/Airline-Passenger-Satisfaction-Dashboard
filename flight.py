import streamlit as st
import pandas as pd
import plotly.express as px
from st_aggrid import AgGrid, GridOptionsBuilder

# Define a color-blind-friendly palette using orange and purple
custom_colors = ["#E69F00", "#CC79A7"]  # Orange and Purple


# Load data
@st.cache_data
def load_data():
    return pd.read_csv(r'C:\Users\karni\Downloads\IDP\cleaned_airline_data.csv')


df = load_data()


st.title("Airline Passenger Satisfaction Dashboard")

# --- Summary Metrics ---
st.subheader("Summary Metrics")
kpi1, kpi2, kpi3 = st.columns(3)
with kpi1:
    st.metric("Avg. Flight Distance", f"{df['Flight Distance'].mean():.0f} km")
with kpi2:
    satisfied_pct = df['Satisfaction'].value_counts(normalize=True).get("Satisfied", 0) * 100
    st.metric("Satisfaction Rate", f"{satisfied_pct:.1f}%")
with kpi3:
    avg_age = df['Age'].mean()
    st.metric("Avg. Passenger Age", f"{avg_age:.1f} years")


# --- Filters ---
st.subheader("Cascading Filters - Filter Passengers")


col1, col2 = st.columns(2)


with col1:
    customer_type = st.selectbox("Customer Type", df["Customer Type"].unique())


#with col2:
    #travel_type = st.selectbox("Type of Travel", df["Type of Travel"].unique())


with col2:
    # Class options based on customer type
    if customer_type == "First-time":
        class_options = ["Economy", "Economy Plus"]
    else:  # Returning
        class_options = ["Economy", "Economy Plus", "Business"]
    travel_class = st.selectbox("Class", class_options)


# Apply filters
filtered_df = df[
    (df["Customer Type"] == customer_type) &
    #(df["Type of Travel"] == travel_type) &
    (df["Class"] == travel_class)
    #(df["Gender"].isin(gender))
]


# --- Conditional Visualizations ---
st.subheader("Conditional Content - Show Visualizations")
show_line = st.checkbox("Show Delay by Age (Line Chart)", value=True)
show_pie = st.checkbox("Show Satisfaction Breakdown (Pie Chart)", value=True)
show_bar = st.checkbox("Show Flight Distance by Gender (Bar Chart)", value=True)
show_scatter = st.checkbox("Show Online Boarding vs Satisfaction (Scatter Plot)", value=True)


if filtered_df.empty:
    st.warning("No data available for selected filters.")
else:
    if show_line:
        st.subheader("Dynamic Configuration - Delay by Age")
        delay_type = st.radio("Select Delay Type", ["Departure Delay", "Arrival Delay"], horizontal=True)
        gender_option = st.radio("Select Gender", df["Gender"].unique(), horizontal=True)
        gender_filtered_df = filtered_df[filtered_df["Gender"] == gender_option]
        if gender_filtered_df.empty:
         st.warning("No data for selected gender.")
        else:
         delay_data = gender_filtered_df.groupby("Age")[delay_type].mean().reset_index()
         fig1 = px.line(delay_data, x="Age", y=delay_type, template="plotly_dark", line_shape="spline",
               color_discrete_sequence=custom_colors)
         st.plotly_chart(fig1, use_container_width=True)
        #delay_data = filtered_df.groupby("Age")[delay_type].mean().reset_index()
        #fig1 = px.line(delay_data, x="Age", y=delay_type, template="plotly_dark", line_shape="spline")
        #st.plotly_chart(fig1, use_container_width=True)


    if show_pie:
        pie_data = filtered_df["Satisfaction"].value_counts().reset_index()
        pie_data.columns = ["Satisfaction", "Count"]
        fig2 = px.pie(pie_data, names="Satisfaction", values="Count", color="Satisfaction",
              color_discrete_sequence=custom_colors, template="plotly_dark")

        st.plotly_chart(fig2, use_container_width=True)


    if show_bar:
        dist_data = filtered_df.groupby("Gender")["Flight Distance"].mean().reset_index()
        fig3 = px.bar(dist_data, x="Gender", y="Flight Distance", color="Gender",
              color_discrete_sequence=custom_colors, template="plotly_dark")

        st.plotly_chart(fig3, use_container_width=True)


    if show_scatter:
        fig4 = px.scatter(filtered_df, x="Online Boarding", y="Flight Distance", color="Satisfaction",
                  size="Arrival Delay", template="plotly_dark",
                  color_discrete_sequence=custom_colors)

        st.plotly_chart(fig4, use_container_width=True)


# --- Data Table ---
st.subheader("Data Table")
if st.checkbox("Show Full Interactive Data Table"):
    gb = GridOptionsBuilder.from_dataframe(filtered_df)
    gb.configure_pagination()
    gb.configure_default_column(filter=True, sortable=True)
    grid_options = gb.build()
    AgGrid(filtered_df, gridOptions=grid_options, enable_enterprise_modules=True)