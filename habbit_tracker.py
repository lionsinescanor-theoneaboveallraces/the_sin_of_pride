import json
import os
import re


USERS_FILE = "users.json"
ACTIVE_FILE = "active.json"
HABIT_FILE = "habit.json"
BLOCKED_FILE = "blocked.json"




def check_password(password):

    pattern = r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$"

    return re.match(pattern, password)


def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as file:
            return json.load(file)
    return {}



def save_users(users):
    with open(USERS_FILE, "w") as file:
        json.dump(users, file, indent=4)



def sign_up(users):

    username = input("Create username: ")

    if username in users:
        print("Username already exists.")
        return


    while True:

        password = input(
            "Create password (8+ chars, A-Z, a-z, number, symbol): "
        )


        if check_password(password):
            break

        else:
            print("\nPassword too weak!")
            print("Must contain:")
            print("- 8 characters minimum")
            print("- Uppercase letter")
            print("- Lowercase letter")
            print("- Number")
            print("- Symbol (@$!%*?&)")


    users[username] = {
        "password": password
    }


    save_users(users)

    print("Account created successfully!")



def login(users):

    username = input("Username: ")
    password = input("Password: ")


    if username in users and users[username]["password"] == password:

        print(f"\nWelcome back, {username}!")
        return username


    print("Invalid username or password.")
    return None





def load_data():

    if os.path.exists(ACTIVE_FILE):
        with open(ACTIVE_FILE, "r") as f:
            active = json.load(f)
    else:
        active = {}


    if os.path.exists(HABIT_FILE):
        with open(HABIT_FILE, "r") as f:
            habit = json.load(f)
    else:
        habit = {}


    return active, habit




def save_data(active, habit):

    with open(ACTIVE_FILE, "w") as f:
        json.dump(active, f, indent=4)


    with open(HABIT_FILE, "w") as f:
        json.dump(habit, f, indent=4)





def update_habit(entry, active, habit):

    if entry in active:

        active[entry] += 1


    elif entry in habit:

        habit[entry] += 1


    else:

        active[entry] = 1



    for h in list(active.keys()):

        if active[h] > 5:

            habit[h] = active[h]
            del active[h]


    save_data(active, habit)




def load_blocked():

    if os.path.exists(BLOCKED_FILE):

        with open(BLOCKED_FILE,"r") as f:
            return json.load(f)

    return []





def save_blocked(blocked):

    with open(BLOCKED_FILE,"w") as f:

        json.dump(blocked,f,indent=4)




def menu(username):


    active, habit = load_data()
    blocked = load_blocked()



    while True:


        print("\n--- USER MENU ---")
        print("1. Add habit")
        print("2. View habits")
        print("3. Block habit")
        print("4. Logout")


        choice = input("Choose: ")




        if choice == "1":


            entry = input("Enter habit: ")


            if entry in blocked:

                print(
                f"WARNING: You are trying to stop '{entry}'"
                )



            update_habit(entry,active,habit)

            print("Habit updated!")





        elif choice == "2":


            print("\n--- HABITS ---")

            print("Active habits:")

            for x,y in active.items():
                print(x,":",y)



            print("\nBackup habits:")

            for x,y in habit.items():
                print(x,":",y)



            print("\nBlocked:")

            print(blocked)






        elif choice == "3":


            block = input(
            "Which habit do you want to stop? "
            )


            if block not in blocked:

                blocked.append(block)

                save_blocked(blocked)

                print("Habit blocked!")

            else:

                print("Already blocked")







        elif choice == "4":

            print("Logging out...")
            break





        else:

            print("Invalid choice")





def main():


    users = load_users()



    while True:


        print("\n--- MAIN MENU ---")
        print("1. Sign Up")
        print("2. Login")
        print("3. Exit")


        choice = input("Choose: ")




        if choice == "1":

            sign_up(users)




        elif choice == "2":


            username = login(users)

            if username:

                menu(username)





        elif choice == "3":

            print("Goodbye!")
            break





        else:

            print("Invalid choice")





if __name__ == "__main__":

    main()