import os
import getpass
import sys

# Termux এর ডেটা ফাইল পাথ: এখানে ইউজারনেম/পাসওয়ার্ড সেভ করা হবে
DATA_DIR = '/data/data/com.termux/files/usr/share/'
LOCK_FILE = os.path.join(DATA_DIR, "usr_nd_pwd.txt")

# গ্লোবাল কনস্ট্যান্ট (রঙের কোড)
endc = '\033[0m'
red = '\033[31m'
green = '\033[32m'
yellow = '\033[33m'
blue = '\033[34m'
magneto = '\033[36m'

# --- মেনু ফাংশন ---
def main_menu():
    dash = '-'
    print(blue + '\n' + dash * 15 + 'Main-Menu' + dash * 15)
    print(yellow + '''
    1. Register (Set New Lock)
    2. Login (Check Credentials)
    3. Remove Lock
    4. Exit\n''' + endc)
    print(blue + '\n' + dash * 13 + 'Select option' + dash * 13)

# --- রেজিস্ট্রেশন ফাংশন ---
def register():
    dash = '-'
    print(blue + '\n' + dash * 15 + 'Register' + dash * 15)
    
    usr = input(blue + '\nEnter username : ' + endc).strip()
    # getpass ব্যবহার করে সিকিউর পাসওয়ার্ড ইনপুট
    pw = getpass.getpass(prompt=green + '\nEnter password : ' + endc, stream=sys.stderr)
    rpw = getpass.getpass(prompt=green + '\nRetype password : ' + endc, stream=sys.stderr)

    if pw == rpw and usr:
        # ডিরেক্টরি তৈরি করুন যদি না থাকে
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
            
        try:
            with open(LOCK_FILE, 'w') as usrpwd:
                usrpwd.write(usr + '\n')
                usrpwd.write(pw + '\n')
            print(magneto + '\nRegistered Successfully. Now restart Termux.')
        except Exception as e:
            print(red + f"Error saving file: {e}")
            
    elif not usr:
         print(red + "Username cannot be empty.")
    else:
        print(red + "Password doesn't match")
        
    print(blue + '\n' + dash * 15 + 'Complete' + dash * 15)

# --- লগইন ফাংশন ---
def check_usr_pass(interactive=False):
    dash = '-'
    
    if not os.path.exists(LOCK_FILE):
        if interactive:
            print(red + '\n\t[×] Lock file not found. Please register first. [×]' + endc)
        return False

    if interactive:
        print(blue + '\n' + dash * 15 + 'Login' + dash * 15)
    
    username = input(yellow + '\n\t[+] Username : ' + endc).strip()
    password = getpass.getpass(prompt=yellow + '\n\t[*] Password : ' + endc, stream=sys.stderr)
    
    try:
        with open(LOCK_FILE, 'r') as usrpwd:
            lines = usrpwd.readlines()
            
        if len(lines) >= 2:
            stored_usr = lines[0].strip()
            stored_pwd = lines[1].strip()
            
            if username == stored_usr and password == stored_pwd:
                return True
            else:
                print(red + '\n\t\t[×] Invalid username or password [×]' + endc)
                return False
        else:
            print(red + '\n\tLock file is corrupted or empty. Please re-register.')
            return False
            
    except Exception as e:
        print(red + f'\n\tAn error occurred during login: {e}' + endc)
        return False
    finally:
        if interactive:
            print(blue + '\n' + dash * 13 + 'Completed' + dash * 13)


# --- রিমুভ ফাংশন ---
def remove():
    dash = '-'
    print(blue + '\n' + dash * 40)
    
    if os.path.exists(LOCK_FILE):
        try:
            os.remove(LOCK_FILE)
            print(magneto + '\n\tTermux-Lock disabled successfully. Now restart Termux.')
        except Exception as e:
            print(red + f"\n\tError removing lock file: {e}")
    else:
        print(red + '\n\tYou have already removed your lock')
        
    print(blue + '\n' + dash * 40)

# --- এক্সিট ফাংশন ---
def exit_program(from_menu=False):
    if from_menu:
        print(blue + '\n\tThank you for Using...', endc)
    sys.exit()

# --- লকিং লজিক ---
def termux_lock_system():
    # এটি শুধুমাত্র তখনই চালানো হবে যখন স্ক্রিপ্টটি .bashrc থেকে কল করা হবে (কোন আর্গুমেন্ট ছাড়া)
    if os.path.exists(LOCK_FILE):
        os.system('clear') # টার্মিনাল পরিষ্কার করুন
        try:
            os.system('figlet -c -k -f slant Termux-Lock | lolcat')
        except:
             print("\nTermux-Lock\n")

        print(magneto + '\n\t\t[ ★ Termux - Lock ★ ]\n', endc)
        
        authenticated = False
        attempts = 0
        max_attempts = 3

        while not authenticated and attempts < max_attempts:
            if attempts > 0:
                print(red + f"\n[!] Invalid credentials. {max_attempts - attempts} attempts remaining.")

            authenticated = check_usr_pass(interactive=False)
            attempts += 1
            
        if authenticated:
            # সফল লগইন, প্রোগ্রাম বন্ধ হবে এবং টার্মাক্স চালু হবে
            os.system('clear')
            print(green + '\n\t\t[★] Welcome to the Termux [★]\n' + endc)
            return
        else:
            # ব্যর্থ লগইন, Termux বন্ধ করুন
            print(red + f"\n[!!!] Maximum attempts reached. Termux is closing... [!!!]" + endc)
            os.system('pkill -9 com.termux') # Termux বন্ধ করার কমাণ্ড
            # অথবা sys.exit() ব্যবহার করুন যদি pkill কাজ না করে
            sys.exit()
    
    # যদি লক ফাইল না থাকে, তবে মেনু দেখান
    else:
        print(yellow + "\n[i] Lock file not found. Running setup menu...")
        
        while True:
            main_menu()
            try:
                choice = int(input(magneto + '\nEnter choice : ' + endc))
                menu = {1: register, 2: lambda: check_usr_pass(interactive=True), 3: remove, 4: exit_program}
                
                if choice in menu:
                    menu[choice]()
                    # রেজিস্ট্রেশনের পর লকিং লজিক আবার চেক করুন
                    if choice == 1:
                        print(yellow + "\n[i] Please restart Termux to activate lock.")
                        break
                    elif choice == 4:
                        break
                else:
                    print(red + "Invalid choice. Please select a valid number from the menu.")
            except ValueError:
                print(red + "Invalid input. Please enter a number.")
            except KeyError:
                print(red + "An unexpected error occurred.")


# --- প্রধান প্রোগ্রাম কল ---
if len(sys.argv) > 1 and sys.argv[1] == 'menu':
    # যদি `python termux_lock.py menu` দিয়ে কল করা হয়
    termux_lock_system()
else:
    # ডিফল্টভাবে লকিং লজিক
    termux_lock_system()

