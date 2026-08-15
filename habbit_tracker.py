import json
import os
import re
from datetime import datetime
import streamlit as st


st.set_page_config(
    page_title="Habit Tracker",
    page_icon="🎓",
    layout="wide"
)


USERS_FILE = "users.json"
DATA_FOLDER = "user_data"


def check_password(password):

    pattern = r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$"

    return re.match(pattern, password)


def get_user_folder(username):

    folder = os.path.join(
        DATA_FOLDER,
        username
    )

    if not os.path.exists(folder):
        os.makedirs(folder)

    return folder


def get_user_files(username):

    folder = get_user_folder(username)

    return (
        os.path.join(folder, "active.json"),
        os.path.join(folder, "habit.json"),
        os.path.join(folder, "blocked.json"),
        os.path.join(folder, "sessions.json")
    )

def load_users():

    if os.path.exists(USERS_FILE):

        with open(USERS_FILE, "r") as file:
            return json.load(file)

    return {}


def save_users(users):

    with open(USERS_FILE, "w") as file:
        json.dump(users, file, indent=4)


# -----------------------------
# SESSION STATE
# -----------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = ""

if "session_counts" not in st.session_state:
    st.session_state.session_counts = {}

if "quick_habits" not in st.session_state:
    st.session_state.quick_habits = []

if "current_session" not in st.session_state:
    st.session_state.current_session = ""


# -----------------------------
# SIGN UP
# -----------------------------

def sign_up(users):

    st.subheader("📝 Create Account")

    username = st.text_input(
        "Username",
        key="signup_username"
    )

    password = st.text_input(
        "Password",
        type="password",
        key="signup_password"
    )

    if st.button("Create Account"):

        if username == "":
            st.error("Please enter a username.")

        elif username in users:
            st.error("Username already exists.")

        elif not check_password(password):

            st.error(
                """Password must contain:
• At least 8 characters
• One uppercase letter
• One lowercase letter
• One number
• One symbol (@$!%*?&)
"""
            )

        else:

            users[username] = {
                "password": password,
                "role": "user"
            }

            save_users(users)

            active_file, habit_file, blocked_file, sessions_file = get_user_files(username)

            # Create active.json
            if not os.path.exists(active_file):

                with open(active_file, "w") as f:
                    json.dump({}, f, indent=4)

            # Create habit.json
            if not os.path.exists(habit_file):

                with open(habit_file, "w") as f:
                    json.dump({}, f, indent=4)

            # Create blocked.json
            if not os.path.exists(blocked_file):

                with open(blocked_file, "w") as f:
                    json.dump([], f, indent=4)

            # Create sessions.json
            if not os.path.exists(sessions_file):

                with open(sessions_file, "w") as f:
                    json.dump({}, f, indent=4)

            st.success("Account created successfully!")

            st.balloons()


# -----------------------------
# LOGIN
# -----------------------------

def login(users):

    st.subheader("🔐 Login")

    username = st.text_input(
        "Username",
        key="login_username"
    )

    password = st.text_input(
        "Password",
        type="password",
        key="login_password"
    )

    if st.button("Login"):

        if username == "":
            st.error("Please enter your username.")

        elif username not in users:
            st.error("Username does not exist.")

        elif users[username]["password"] != password:
            st.error("Incorrect password.")

        else:

            st.session_state.logged_in = True

            st.session_state.username = username

            st.session_state.role = users[username].get(
            "role",
            "user"
            )

    
            create_login_session(username)

            st.success(
            f"Welcome back, {username}!"
            )

            st.rerun()

def load_data(username):

    active_file, habit_file, _, _ = get_user_files(username)

    # Load active habits
    if os.path.exists(active_file):

        with open(active_file, "r") as file:
            active = json.load(file)

    else:
        active = {}

    # Load backup habits
    if os.path.exists(habit_file):

        with open(habit_file, "r") as file:
            habit = json.load(file)

    else:
        habit = {}

    return active, habit




def save_data(username, active, habit):

    active_file, habit_file, _, _ = get_user_files(username)

    # Save active habits
    with open(active_file, "w") as file:

        json.dump(
            active,
            file,
            indent=4
        )

    # Save backup habits
    with open(habit_file, "w") as file:

        json.dump(
            habit,
            file,
            indent=4
        )



# -----------------------------
# UPDATE HABIT
# -----------------------------

def update_habit(
    username,
    entry,
    habit_type,
    active,
    habit
):

    entry = entry.strip()

    if entry == "":
        return

    # Existing active habit
    if entry in active:

        active[entry]["count"] += 1

    # Existing backup habit
    elif entry in habit:

        habit[entry]["count"] += 1

    # New habit
    else:

        active[entry] = {
            "count": 1,
            "type": habit_type
        }

    # Move habits to backup after 5 uses
    for h in list(active.keys()):

        if active[h]["count"] > 5:

            habit[h] = active[h]

            del active[h]

    save_data(
        username,
        active,
        habit
    )



def load_blocked(username):

    _, _, blocked_file, _ = get_user_files(username)

    if os.path.exists(blocked_file):

        with open(blocked_file, "r") as file:

            blocked = json.load(file)

    else:

        blocked = []

    return blocked



def save_blocked(username, blocked):

    _, _, blocked_file, _ = get_user_files(username)

    with open(blocked_file, "w") as file:

        json.dump(
            blocked,
            file,
            indent=4
        )

# -----------------------------
# ADD HABIT TYPE
# -----------------------------

def add_habit_type(username, entry, habit_type):

    entry = entry.strip()

    if entry == "":
        return

    active, habit = load_data(username)

    if entry in active:

        active[entry]["type"] = habit_type

    elif entry in habit:

        habit[entry]["type"] = habit_type

    else:

        active[entry] = {
            "count": 1,
            "type": habit_type
        }

    save_data(
        username,
        active,
        habit
    )

def load_sessions(username):

    _, _, _, sessions_file = get_user_files(username)

    if os.path.exists(sessions_file):

        with open(sessions_file, "r") as file:
            return json.load(file)

    return {}



def save_sessions(username, sessions):

    _, _, _, sessions_file = get_user_files(username)

    with open(sessions_file, "w") as file:

        json.dump(
            sessions,
            file,
            indent=4
        )



def create_login_session(username):

    sessions = load_sessions(username)

   
    session_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    
    sessions[session_time] = []


    save_sessions(
        username,
        sessions
    )

    st.session_state.current_session = session_time


def add_to_session(
    username,
    habit_name,
    habit_type
):

    sessions = load_sessions(username)

    session_time = st.session_state.current_session

    if session_time not in sessions:

        sessions[session_time] = []

    sessions[session_time].append({

        "habit": habit_name,

        "type": habit_type

    })

    save_sessions(
        username,
        sessions
    )

# -----------------------------
# MENU
# -----------------------------

def menu(username):

    # Load the user's data
    active, habit = load_data(username)
    blocked = load_blocked(username)

    st.title(f"👋 Welcome, {username}")

    # Sidebar navigation
    option = st.sidebar.radio(
        "Navigation",
        [
            "Home",
            "Add Habit",
            "Quick Habits",
            "View Habits",
            "Progress",
            "Block Habit",
            "Logout"
        ]
    )


    # =================================
    # HOME
    # =================================

    if option == "Home":

        st.header("🏠 Home")

        st.write(
            f"Today's habits for **{username}**"
        )

        sessions = load_sessions(username)

        # Get today's date
        today = datetime.now().strftime("%Y-%m-%d")

        # Store today's habits
        todays_habits = {}

        # Look through all sessions
        for session_time, habits in sessions.items():

            # Only use today's sessions
            if session_time.startswith(today):

                for item in habits:

                    habit_name = item["habit"]
                    habit_type = item["type"]

                    # If we haven't seen this habit today
                    if habit_name not in todays_habits:

                        todays_habits[habit_name] = {
                            "count": 0,
                            "type": habit_type
                        }

                    # Increase today's count
                    todays_habits[habit_name]["count"] += 1


        # Show today's habits
        if todays_habits:

            st.subheader("Today's Habits")

            cols = st.columns(3)

            for i, (name, info) in enumerate(
                todays_habits.items()
            ):

                with cols[i % 3]:

                    button_text = (
                        f"{name} "
                        f"({info['count']})"
                    )

                    if st.button(
                        button_text,
                        key=f"home_{i}_{name}"
                    ):

                        update_habit(
                            username,
                            name,
                            info["type"],
                            active,
                            habit
                        )

                        add_to_session(
                            username,
                            name,
                            info["type"]
                        )

                        st.rerun()

        else:

            st.info(
                "You haven't entered any habits today."
            )


    

    elif option == "Add Habit":

        st.header("➕ Add Habit")

        # Habit name
        entry = st.text_input(
            "Habit Name",
            placeholder="Example: Drink Water"
        )

        # Good or Bad
        habit_type = st.radio(
            "Is this a good or bad habit?",
            [
                "Good",
                "Bad"
            ],
            horizontal=True
        )


        # Add button
        if st.button("Add Habit"):

            entry = entry.strip()

            # Make sure something was entered
            if entry == "":

                st.error(
                    "Please enter a habit."
                )

            # Check blocked habits
            elif entry in blocked:

                st.warning(
                    f"'{entry}' is in your blocked habits."
                )

            else:

                # Add habit to active/backup data
                update_habit(
                    username,
                    entry,
                    habit_type,
                    active,
                    habit
                )

                # Add habit to current login session
                add_to_session(
                    username,
                    entry,
                    habit_type
                )

                # Quick habit tracking
                if entry not in st.session_state.session_counts:

                    st.session_state.session_counts[entry] = 0

                st.session_state.session_counts[entry] += 1


                # Add to quick habits
                if (
                    entry not in st.session_state.quick_habits
                ):

                    st.session_state.quick_habits.append(
                        entry
                    )


                st.success(
                    f"{habit_type} habit added successfully!"
                )

                st.rerun()


    

    elif option == "Quick Habits":

        st.header("⚡ Quick Habits")

        if st.session_state.quick_habits:

            cols = st.columns(3)

            for i, habit_name in enumerate(
                st.session_state.quick_habits
            ):

                with cols[i % 3]:

                    # Check active habits
                    if habit_name in active:

                        count = active[habit_name]["count"]

                        habit_type = active[habit_name]["type"]


                    # Check backup habits
                    elif habit_name in habit:

                        count = habit[habit_name]["count"]

                        habit_type = habit[habit_name]["type"]


                    else:

                        continue


                    if st.button(
                        f"{habit_name} ({count})",
                        key=f"quick_{i}_{habit_name}"
                    ):

                        update_habit(
                            username,
                            habit_name,
                            habit_type,
                            active,
                            habit
                        )

                        add_to_session(
                            username,
                            habit_name,
                            habit_type
                        )

                        st.rerun()

        else:

            st.info(
                "No quick habits yet."
            )




    elif option == "View Habits":

        st.header("📋 Active Habits")

        if active:

            for name, info in active.items():

                st.write(
                    f"**{name}** : "
                    f"{info['count']} "
                    f"({info['type']})"
                )

        else:

            st.info(
                "No active habits yet."
            )


        st.header("📦 Backup Habits")

        if habit:

            for name, info in habit.items():

                st.write(
                    f"**{name}** : "
                    f"{info['count']} "
                    f"({info['type']})"
                )

        else:

            st.info(
                "No backup habits yet."
            )


        st.header("🚫 Blocked Habits")

        if blocked:

            for item in blocked:

                st.write(
                    f"• {item}"
                )

        else:

            st.info(
                "No blocked habits."
            )


        
      

    elif option == "Progress":

        st.header("📊 Habit Progress")

        sessions = load_sessions(username)

        

        daily_data = {}

        for session_time, habits in sessions.items():

            # Get only the date
            date = session_time.split(" ")[0]

            # Create the date if it doesn't exist
            if date not in daily_data:

                daily_data[date] = {
                    "Good": 0,
                    "Bad": 0
                }

            # Count habits
            for item in habits:

                if item["type"] == "Good":

                    daily_data[date]["Good"] += 1

                elif item["type"] == "Bad":

                    daily_data[date]["Bad"] += 1


        

        if not daily_data:

            st.info(
                "You don't have enough habit data "
                "to display a chart yet."
            )

        else:

            

            sorted_dates = sorted(
                daily_data.keys()
            )


            

            chart_data = {}

            for date in sorted_dates:

                chart_data[date] = {
                    "Good Habits":
                        daily_data[date]["Good"],

                    "Bad Habits":
                        daily_data[date]["Bad"]
                }


           

            st.subheader(
                "📈 Good vs Bad Habits by Day"
            )

            st.bar_chart(chart_data)


            

            total_good = 0
            total_bad = 0

            for date in sorted_dates:

                total_good += daily_data[date]["Good"]

                total_bad += daily_data[date]["Bad"]


            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "🟢 Total Good Habits",
                    total_good
                )

            with col2:

                st.metric(
                    "🔴 Total Bad Habits",
                    total_bad
                )


           
            if len(sorted_dates) >= 2:

                previous_date = sorted_dates[-2]

                latest_date = sorted_dates[-1]

                previous_bad = daily_data[
                    previous_date
                ]["Bad"]

                latest_bad = daily_data[
                    latest_date
                ]["Bad"]


                # Bad habits went UP
                if latest_bad > previous_bad:

                    st.error(
                        "⚠️ Your bad habits increased "
                        "compared with your previous "
                        "recorded day. Try to reduce "
                        "them and focus on positive habits."
                    )


                # Bad habits went DOWN
                elif latest_bad < previous_bad:

                    st.success(
                        "🎉 Great work! Your bad habits "
                        "decreased compared with your "
                        "previous recorded day. "
                        "Keep going!"
                    )


                # No change
                else:

                    st.warning(
                        "⚖️ Your number of bad habits "
                        "has stayed the same compared "
                        "with your previous recorded day."
                    )

            else:

                st.info(
                    "You need at least two days of "
                    "habit data before we can detect "
                    "whether your bad habits are "
                    "increasing or decreasing."
                )


    
    elif option == "Block Habit":

        st.header("🚫 Block Habit")

        block = st.text_input(
            "Enter the habit you want to block",
            placeholder="Example: Smoking"
        )


        if st.button("Block Habit"):

            block = block.strip()

            if block == "":

                st.error(
                    "Please enter a habit."
                )

            elif block in blocked:

                st.warning(
                    "This habit is already blocked."
                )

            else:

                blocked.append(block)

                save_blocked(
                    username,
                    blocked
                )

                st.success(
                    f"'{block}' has been blocked."
                )




    elif option == "Logout":

        st.header("🚪 Logout")

        if st.button("Logout"):

            st.session_state.logged_in = False

            st.session_state.username = ""

            st.session_state.role = ""

            st.session_state.quick_habits = []

            st.session_state.session_counts = {}

            st.session_state.current_session = ""

            st.success(
                "Logged out successfully."
            )

            st.rerun()

def main():

    users = load_users()

    # User is logged in
    if st.session_state.logged_in:

        menu(
            st.session_state.username
        )

    # User is not logged in
    else:

        st.title("🎓 Habit Tracker")

        page = st.sidebar.selectbox(
            "Choose an option",
            [
                "Login",
                "Sign Up"
            ]
        )

        if page == "Login":

            login(users)

        elif page == "Sign Up":

            sign_up(users)



if __name__ == "__main__":

    main()