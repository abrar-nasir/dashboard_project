import matplotlib.pyplot as plt
import streamlit as st

import charts
from filters import load_data, apply_filters

st.set_page_config(page_title="NYC Airbnb Dashboard", layout="wide")


@st.cache_data
def get_data():
    return load_data()


def reset_filters():
    # A new number gives every filter a new key, so all of them start fresh
    st.session_state.reset_count = st.session_state.get("reset_count", 0) + 1


def show(*chart_functions):
    for column, chart in zip(st.columns(len(chart_functions)), chart_functions):
        fig = chart(data)
        column.pyplot(fig)
        plt.close(fig)


df = get_data()

st.title("NYC Airbnb Dashboard")
st.write("Explore prices, room types, reviews and availability of "
         "Airbnb listings in New York City.")

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")

first = df["last_review"].min().date()
last = df["last_review"].max().date()
low, high = int(df["price"].min()), int(df["price"].max())
n = st.session_state.get("reset_count", 0)

dates = st.sidebar.date_input("Last review date range", (first, last),
                              min_value=first, max_value=last, key=f"dates{n}")
areas = st.sidebar.multiselect("Area", sorted(df["neighbourhood_group"].unique()),
                               key=f"areas{n}")
price = st.sidebar.slider("Price range ($)", low, high, (low, high),
                          key=f"price{n}")
rooms = st.sidebar.multiselect("Room type", sorted(df["room_type"].unique()),
                               key=f"rooms{n}")
search = st.sidebar.text_input("Search listing name", key=f"search{n}")
st.sidebar.button("Reset filters", on_click=reset_filters)

if len(dates) != 2:
    st.info("Select both a start date and an end date.")
    st.stop()

data = apply_filters(df, dates, areas, price, rooms, search)

if len(data) < 2 or data["last_review"].notna().sum() == 0:
    st.warning("Not enough data for these filters. Change or reset the filters.")
    st.stop()

# ---------- KPI cards ----------
cards = st.columns(5)
cards[0].metric("Total listings", f"{len(data):,}")
cards[1].metric("Average price", f"${data['price'].mean():,.0f}")
cards[2].metric("Average rating", f"{data['review_rate_number'].mean():.2f}")
cards[3].metric("Lowest price", f"${data['price'].min():,.0f}")
cards[4].metric("Highest price", f"${data['price'].max():,.0f}")

# ---------- Charts ----------
st.header("Listings Overview")
show(charts.pie_chart, charts.count_plot)

st.header("Price Analysis")
show(charts.histogram, charts.bar_chart)
show(charts.box_plot, charts.violin_plot)

st.header("Trends Over Time")
show(charts.line_chart, charts.area_chart)

st.header("Relationships")
show(charts.scatter_plot, charts.heatmap)


# ---------- Explore any column ----------
st.header("Explore Any Column")

skip = ["id", "host_id"]
numbers = [c for c in df.select_dtypes(include="number").columns if c not in skip]
categories = [c for c in df.select_dtypes(exclude=["number", "datetime"]).columns
              if 1 < df[c].nunique() <= 30]

left, right = st.columns(2)
number = left.selectbox("Numeric column", numbers)
category = right.selectbox("Category column", categories)

for column, fig in [(left, charts.histogram(data, number)),
                    (right, charts.count_plot(data, category))]:
    column.pyplot(fig)
    plt.close(fig)