"""
CS 230 Final Project: Central Park Squirrel Explorer
Student: Anna Bang
Section: CS 230 - 5
Dataset: 2018 Central Park Squirrel Census, NYC Open Data
App URL: https://central-park-squirrel-explorer-hgwb9eciwk3yavabxs4pw6.streamlit.app/
Description: Explore historical squirrel locations, activities, and fur colors.
AI coding partner: ChatGPT 
Other references: CS 230 lecture materials
"""

#[DEPLOY] 
# I published the squirrel application using GitHub
# and Streamlit Community Cloud.
# The requirements.txt file lists Streamlit, Pandas, and PyDeck.
# I kept the CSV file inside the Data folder so the
# application could find it when running online.
# I tested the published app and confirmed that it
# displayed all 3,023 squirrel sightings.

# Run with: streamlit run app.py

import os
import pandas as pd
import streamlit as st
import pydeck as pdk

# The activity names shown to visitors and the column names in the dataset.
ACTIVITIES = {
    "Running": "running",
    "Chasing": "chasing",
    "Climbing": "climbing",
    "Eating": "eating",
    "Foraging": "foraging"
}
#[DICT_DRIVEN] AUGMENT 
# Added activity descriptions to help visitors understand
# the behavior they select in the dropdown menu.
# Example: Selecting "Eating" looks up ACTIVITY_DESCRIPTIONS["Eating"]
# and displays "Squirrels recorded eating." below the dropdown.

ACTIVITY_DESCRIPTIONS = {
    "Running": "Squirrels recorded running.",
    "Chasing": "Squirrels recorded chasing.",
    "Climbing": "Squirrels recorded climbing.",
    "Eating": "Squirrels recorded eating.",
    "Foraging": "Squirrels recorded looking for food."
}
# Colors used for squirrel markers on the map and fur colors on the pie chart.
FUR_COLORS = {
    "Gray": "#788696",
    "Cinnamon": "#BD6234",
    "Black": "#2B3241",
    "Unknown": "#DAB156"
}


def read_squirrels():
    """Read the CSV and make the age and fur-color values consistent."""
    filename = os.path.join("Data", "central_park_squirrels_2018.csv")

#[INPUT_CHECK] IDENTIFY & EXPLAIN 
# This code checks that the squirrel data file can be opened.
# If the file is missing or unreadable, it shows an error message.
# It also checks that the dataset has all the required columns.
# Example: If the CSV file is missing, FileNotFoundError displays
# "The squirrel CSV is missing. Check the Data folder."
# and st.stop() stops the application.
# If the age column is missing, the program shows
# "The dataset is missing the column: age" and stops.

    try:
        squirrels = pd.read_csv(filename)
    except FileNotFoundError:
        st.error("The squirrel CSV is missing. Check the Data folder.")
        st.stop()
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        st.error("The squirrel CSV could not be read. Check the file.")
        st.stop()

    # Check for the columns the three questions need.
    needed = ["age", "primary_fur_color", "lat", "lon", "hectare"]
    for column in ACTIVITIES.values():
        needed.append(column)
    for column in needed:
        if column not in squirrels.columns:
            st.error(f"The dataset is missing the column: {column}")
            st.stop()
    
#[STR_CLEAN] IDENTIFY & EXPLAIN 
# This code cleans the age column so the values are consistent.
# Missing ages are replaced with "Unknown".
# Extra spaces are removed and capitalization is corrected.
# Example: " adult " becomes "Adult" after cleaning.
# If the age is "?", it is replaced with "Unknown".
    squirrels["age"] = squirrels["age"].fillna("Unknown")
    squirrels["age"] = squirrels["age"].str.strip().str.title()
    squirrels["age"] = squirrels["age"].replace("?", "Unknown")

    squirrels["primary_fur_color"] = squirrels["primary_fur_color"].fillna("Unknown")
    squirrels["primary_fur_color"] = squirrels["primary_fur_color"].str.strip().str.title()

    # Convert any invalid coordinates to missing values for the map.
    squirrels["lat"] = pd.to_numeric(squirrels["lat"], errors="coerce")
    squirrels["lon"] = pd.to_numeric(squirrels["lon"], errors="coerce")
    return squirrels



# Original AI-generated function, kept for comparison.
# def filter_sightings(squirrels, fur_color="All colors", activity="Any activity", age="All ages"):
#     selected = squirrels
#
#     if fur_color != "All colors":
#         selected = selected[selected["primary_fur_color"] == fur_color]
#
#     if activity != "Any activity":
#         column = ACTIVITIES[activity]
#         selected = selected[selected[column] == True]
#
#     if age != "All ages":
#         selected = selected[selected["age"] == age]
#
#     return selected

#[AI_REWRITE] 
# The original filter_sightings function is kept above for comparison.
# The revised version separates each filter into smaller steps using
# color_matches, activity_matches, and age_matches.
# This makes it easier to understand how the filters work.
# I also tested removing the unnecessary == True comparison
# from the activity filter.
# Gray, Foraging, and Adult returned 1,046 matching sightings.
# Black, Running, and Juvenile returned 0 without an error.

#[REUSE_FUNC] IDENTIFY & EXPLAIN
# This function filters squirrel sightings based on the visitor's choices.
# The default parameters allow the function to work without every filter.
# The map, activity chart, and fur-color chart all use this function.
# Example: filter_sightings(squirrels, age="Adult") returns
# 2,568 adult squirrel sightings from the dataset.
# Fur color and activity stay at their default settings.

def filter_sightings(squirrels, fur_color="All colors", activity="Any activity", age="All ages"):

    # Start with all squirrel sightings.
    selected = squirrels

    # Filter squirrels by fur color.
    if fur_color != "All colors":
        color_matches = selected["primary_fur_color"] == fur_color
        selected = selected[color_matches]

    # Filter squirrels by activity.
    if activity != "Any activity":
        column = ACTIVITIES[activity]
        activity_matches = selected[column]
        selected = selected[activity_matches]

    # Filter squirrels by age.
    if age != "All ages":
        age_matches = selected["age"] == age
        selected = selected[age_matches]

    # Return the matching squirrel sightings.
    return selected




def show_map(squirrels):
    st.header("1. Where were squirrels spotted?")
    st.write("Filter the 2018 sightings by fur color, activity, and age.")
#[LIST_COMP] AUGMENT 
# This list comprehension creates the fur-color choices for the dropdown.
# It uses the colors already stored in the FUR_COLORS dictionary.
# Example: The list contains "All colors", "Gray", "Cinnamon",
# "Black", and "Unknown".
# This makes it easier to update the dropdown choices because
# they come from the dictionary instead of a separate list.
    fur_choices = ["All colors"] + [color for color in FUR_COLORS]
    left, middle, right = st.columns(3)
    with left:
        fur_color = st.selectbox("Fur color", fur_choices)
    with middle:
        activity = st.selectbox("Activity", ["Any activity"] + list(ACTIVITIES.keys()))
    with right:
        age = st.selectbox("Age", ["All ages", "Adult", "Juvenile", "Unknown"])

    selected = filter_sightings(squirrels, fur_color, activity, age)
    st.write(f"Sightings matching your choices: {len(selected):,}")

    # Only rows with usable coordinates can appear on a map.
    map_data = selected.dropna(subset=["lat", "lon"]).copy()
    map_data = map_data[(map_data["lat"] > 40) & (map_data["lat"] < 41)]
    map_data = map_data[(map_data["lon"] > -74.5) & (map_data["lon"] < -73)]

    if len(map_data) == 0:
        st.warning("No mapped sightings match these selections. Try different filters.")
        return

    # Each point has a color matching its squirrel's primary fur color.
    marker_colors = []
    for color in map_data["primary_fur_color"]:
        marker_colors.append(FUR_COLORS.get(color, FUR_COLORS["Unknown"]))
    map_data["marker_color"] = marker_colors
    
    # Convert the squirrel marker colors for PyDeck.
    rgb_colors = []

    for color in map_data["marker_color"]:
        red = int(color[1:3], 16)
        green = int(color[3:5], 16)
        blue = int(color[5:7], 16)
        rgb_colors.append([red, green, blue, 190])

    map_data["marker_rgb"] = rgb_colors

    # Create the squirrel markers.
    squirrel_layer = pdk.Layer(
        "ScatterplotLayer",
        data=map_data,
        get_position="[lon, lat]",
        get_fill_color="marker_rgb",
        get_radius=8,
        radius_min_pixels=3,
        pickable=True,
        auto_highlight=True
    )

    # Center the map on the selected squirrel sightings.
    view = pdk.ViewState(
        latitude=map_data["lat"].mean(),
        longitude=map_data["lon"].mean(),
        zoom=12,
        pitch=0
    )

    # Show information when visitors hover over a squirrel.
    squirrel_map = pdk.Deck(
        layers=[squirrel_layer],
        initial_view_state=view,
        map_style=None,
        tooltip={
            "html": "<b>Fur color:</b> {primary_fur_color}<br/>"
                    "<b>Age:</b> {age}<br/>"
                    "<b>Hectare:</b> {hectare}"
        }
    )

    st.pydeck_chart(squirrel_map)

    # Visitors can inspect individual sightings in the table below the map.
    with st.expander("View matching squirrel records"):
        st.dataframe(map_data[["age", "primary_fur_color", "hectare", "lat", "lon"]])

    st.write("Marker colors: gray = gray fur, brown = cinnamon fur, dark = black fur, gold = unknown.")
    st.caption("These are historical observation locations, not live squirrel locations.")


def show_activities(squirrels):
    st.header("2. Which activities were most common for an age group?")
    age = st.selectbox("Choose a squirrel age", ["Adult", "Juvenile", "Unknown"])
    selected = filter_sightings(squirrels, age=age)

    if len(selected) == 0:
        st.warning("No sightings for that age. Choose another age.")
        return

    counts = {}
    for label, column in ACTIVITIES.items():
        counts[label] = int(selected[column].sum())

    counts = pd.Series(counts).sort_values(ascending=False)

    
    #[MANUAL_CALC] AUGMENT 
    # This code uses a for loop to find the highest activity count.
    # The loop checks each number and keeps the largest one.
    # Pandas .max() is then used to check the answer.
    # Example: For Adult squirrels, the loop returned 1,273 sightings.
    # Pandas also returned 1,273, so both calculations matched.
    # This helps confirm that the activity counts are correct.

    highest_count = 0

    for count in counts:
        if count > highest_count:
            highest_count = count

    # Compare the answer with Pandas.
    pandas_highest = counts.max()

    if highest_count == pandas_highest:
        st.caption(f"Highest activity count: {highest_count:,} sightings. Verified with Pandas.")
    else:
        st.warning("The manual calculation does not match Pandas.")

    st.metric("Sightings for this age", f"{len(selected):,}")

    # Streamlit creates the bar chart from the sorted activity totals.
    st.subheader(f"Recorded Activities for {age} Squirrels (2018)")
    chart_data = counts.rename_axis("Activity").reset_index(name="Sightings")
    st.bar_chart(chart_data, x="Activity", y="Sightings", color="#228B22",
                 x_label="Activity", y_label="Number of sightings")

    st.write("The most commonly recorded activity in this group was "
             f"{counts.index[0].lower()} ({counts.iloc[0]:,} sightings).")
    st.caption("A sighting can record more than one activity, so bar totals may exceed the number of squirrels.")


def show_fur_colors(squirrels):
    st.header("3. What fur colors were seen during an activity?")
    activity = st.selectbox("Choose an activity", list(ACTIVITIES.keys()), index=4)
    st.caption(ACTIVITY_DESCRIPTIONS[activity])
    selected = filter_sightings(squirrels, activity=activity)

    if len(selected) == 0:
        st.warning("No sightings recorded this activity. Try another one.")
        return

    counts = selected["primary_fur_color"].value_counts()
    chart_data = counts.rename_axis("Fur color").reset_index(name="Sightings")
    chart_data["Percent"] = (chart_data["Sightings"] / len(selected) * 100).round(1)

    # The pie chart is made with Streamlit, using a chart description dictionary.
    # Smaller slices can be examined in the legend and table instead of overlapped labels.
    chart_spec = {
        "mark": {"type": "arc", "outerRadius": 150},
        "encoding": {
            "theta": {"field": "Sightings", "type": "quantitative"},
            "color": {
                "field": "Fur color",
                "type": "nominal",
                "scale": {
                    "domain": list(FUR_COLORS.keys()),
                    "range": list(FUR_COLORS.values())
                },
                "legend": {"title": "Primary fur color"}
            },
            "tooltip": [
                {"field": "Fur color", "type": "nominal"},
                {"field": "Sightings", "type": "quantitative"},
                {"field": "Percent", "type": "quantitative", "format": ".1f",
                 "title": "Percent (%)"}
            ]
        }
    }
    st.subheader(f"Fur Colors of Squirrels Recorded {activity} (2018)")
    st.vega_lite_chart(chart_data, chart_spec)

    st.write(f"Total sightings with {activity.lower()} recorded: {len(selected):,}")
    st.dataframe(chart_data)
    st.caption("The chart shows the proportion of each fur color among sightings with this activity.")


def main():
    st.title("Central Park Squirrel Explorer")
    st.write("Explore 3,023 squirrel sightings recorded in Central Park during October 2018.")

    squirrels = read_squirrels()
    st.sidebar.header("Explore the squirrels")
    page = st.sidebar.radio("Choose a question", [
        "Sightings Map", "Activities by Age", "Fur Colors by Activity", "About the Data"
    ])

    if page == "Sightings Map":
        show_map(squirrels)
    elif page == "Activities by Age":
        show_activities(squirrels)
    elif page == "Fur Colors by Activity":
        show_fur_colors(squirrels)
    else:
        st.header("About the Data")
        st.write(f"Total squirrel sightings in this dataset: {len(squirrels):,}")
        st.write("Data source: NYC Open Data, 2018 Central Park Squirrel Census.")
        st.write("Volunteers observed squirrels in Central Park over two weeks in October 2018.")
        st.write("Some entries did not have an age or fur color, so the app labels these as Unknown.")
        st.write("A sighting is one recorded observation; the data does not count every squirrel in the park.")
        st.write("Because these observations are from 2018, the map cannot predict where squirrels are today.")
        st.write("The activity fields may overlap: squirrels could be eating and foraging in one sighting.")
        st.dataframe(squirrels[["age", "primary_fur_color", "running", "chasing",
                                "climbing", "eating", "foraging"]].head(12))


main()
