# ============================================================
# SECTION 1: IMPORTS + CONFIG
# Yeh section libraries load karta hai aur common services define karta hai
# ============================================================

import socket          # Network connections banane ke liye
import sys             # Program exit karne ke liye
import time            # Time measure karne ke liye
from concurrent.futures import ThreadPoolExecutor  # Fast parallel scanning

# Common ports aur unki services (port -> name)
COMMON_SERVICES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 111: "RPC", 135: "MSRPC", 139: "NetBIOS",
    143: "IMAP", 443: "HTTPS", 445: "SMB", 993: "IMAPS", 995: "POP3S",
    1433: "MSSQL", 1521: "Oracle", 2049: "NFS", 3306: "MySQL",
    3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 6379: "Redis",
    8080: "HTTP-Proxy", 8443: "HTTPS-Alt", 27017: "MongoDB"
}


# ============================================================
# SECTION 2: TARGET VALIDATION + SERVICE LOOKUP
# Yeh section target check karta hai aur port ka service name deta hai
# ============================================================

def validate_target(target):
    # Domain/IP ko IP address mein convert karo
    # Galat input ho to error dikha ke program band karo
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        print(f"[ERROR] '{target}' is not a valid IP or domain.")
        sys.exit(1)


def get_service_name(port):
    # Agar port common list mein hai to naam do, warna "Unknown"
    return COMMON_SERVICES.get(port, f"Unknown (Port {port})")


# ============================================================
# SECTION 3: SINGLE PORT SCANNER
# Yeh section ek port check karta hai (open ya closed)
# ============================================================

def scan_port(ip, port, timeout=0.5):
    # TCP socket banao
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)   # 0.5 second wait karo, zyada nahi
    try:
        # connect_ex() = 0 matlab port OPEN, warna CLOSED
        return sock.connect_ex((ip, port)) == 0
    except Exception:
        return False           # Koi error = closed maano
    finally:
        sock.close()           # Socket hamesha band karo


# ============================================================
# SECTION 4: RANGE SCANNER (MULTITHREADING)
# Yeh section 500 threads se ek saath kai ports check karta hai
# ============================================================

def scan_range(ip, start_port, end_port, max_workers=500):
    # Windows par threads limit hoti hai, isliye 300 tak cap karo
    if sys.platform == "win32" and max_workers > 300:
        max_workers = 300

    open_ports = []                        # Open ports yahan save honge
    executor = ThreadPoolExecutor(max_workers=max_workers)  # Thread pool banao

    try:
        # Har port ke liye ek task submit karo
        futures = {
            executor.submit(scan_port, ip, port): port
            for port in range(start_port, end_port + 1)
        }

        # Jab task complete ho, result check karo
        for future in futures:
            port = futures[future]
            try:
                if future.result():        # Port open hai?
                    open_ports.append(port)
                    print(f"[OPEN] Port {port:<5} -> {get_service_name(port)}")
            except Exception:
                pass                       # Error ignore, scan rukna nahi chahiye

    except KeyboardInterrupt:
        # Ctrl+C dabaya = threads cleanly stop karo
        print("\n[INFO] Stopping scan...")
        executor.shutdown(wait=False, cancel_futures=True)
        raise
    finally:
        executor.shutdown(wait=True)       # Sab threads finish hone do

    return open_ports


# ============================================================
# SECTION 5: MAIN PROGRAM + ENTRY POINT
# Yeh section user se input leta hai aur scan start karta hai
# ============================================================

def main():
    print("=" * 55)
    print("        SIMPLE PORT SCANNER (65535 Ports)")
    print("=" * 55)

    # Target lo aur validate karo
    target = input("Enter target IP or domain: ").strip()
    if not target:
        print("[ERROR] Target cannot be empty.")
        sys.exit(1)

    ip = validate_target(target)
    print(f"[INFO] Target '{target}' resolved to IP: {ip}")

    # Full scan ya custom range?
    choice = input("Full scan or custom range? (full/range): ").strip().lower()

    if choice == "range":
        try:
            start = int(input("Start port (1-65535): "))
            end = int(input("End port (1-65535): "))
            # Range sahi hai? (1 se 65535 ke beech, start <= end)
            if start < 1 or end > 65535 or start > end:
                print("[ERROR] Invalid port range.")
                sys.exit(1)
        except ValueError:
            print("[ERROR] Please enter a number.")
            sys.exit(1)
    else:
        start, end = 1, 65535              # Default = full scan

    print(f"[INFO] Scanning ports {start} to {end}...")
    start_time = time.time()

    # Scan chalao (Ctrl+C handle karo)
    try:
        open_ports = scan_range(ip, start, end)
    except KeyboardInterrupt:
        print("\n[INFO] Scan stopped by user.")
        sys.exit(0)

    # Final summary print karo
    elapsed = time.time() - start_time
    print("\n" + "=" * 55)
    print(f"Scan Complete! Time: {elapsed:.2f} seconds")
    print(f"Total OPEN ports: {len(open_ports)}")
    print("=" * 55)

    if open_ports:
        print("\nOPEN PORTS LIST:")
        for p in open_ports:
            print(f"  {p:<5} -> {get_service_name(p)}")
    else:
        print("No open ports found.")


# Program yahan se start hota hai
if __name__ == "__main__":
    main()


# MODULE 5 – M SAQIB – COMPLETE TAYYARI
#
# PART 1 – PEHLE YE SAMJHO: PORT SCANNER HAI KYA?
#
#
# Computer ko aik bari building samjho.
# Us building ke bohat saare darwaze hain. Har darwaze ka number hai.
# In darwazon ko PORT kehte hain.
# Total darwaze: 1 se 65535 tak.
#
# Har darwaze ke peeche aik kaam hota hai:
# Darwaza 80 khula ho to website chalti hai.
# Darwaza 22 khula ho to SSH chalti hai.
# Darwaza 3306 khula ho to MySQL database chalta hai.
#
# OPEN port matlab: Darwaza khula hai, andar koi service hai.
# CLOSED port matlab: Darwaza band hai, andar kuch nahi.
#
# Hamara program har darwaze ko knock karke check karta hai:
# Khula hai ya band?
# Jo khule milte hain, unki list bana kar dikha deta hai.
# Bas yehi port scanner hai. Is se zyada kuch nahi.
#
# Tumhara Module 5 kya karta hai?
# Baqi 4 modules asal check karne ka kaam karte hain.
# Tumhara module program ka manager hai:
# User se poochta hai kis ko scan karna hai,
# kitne ports scan karne hain,
# phir scan chalata hai,
# akhir me result aur time dikhata hai.
# Tum na ho to program start hi nahi hoga.
#
# PART 2 – MODULE 5 KA CODE, LINE BY LINE
#
#
# def main():
#     print("=" * 55)
#     print("        SIMPLE PORT SCANNER (65535 Ports)")
#     print("=" * 55)
#
# def matlab function banana. main naam ka function banaya.
# print screen par likhta hai.
# "=" * 55 matlab = ko 55 dafa likho, aik line ban jayegi.
# Ye sirf sajawat hai, title ke upar neeche line.
#
#
#     target = input("Enter target IP or domain: ").strip()
#     if not target:
#         print("[ERROR] Target cannot be empty.")
#         sys.exit(1)
#
# input() user se type karwata hai. Jo user likhega wo target me save hoga.
# .strip() aage peeche ki faltu spaces hata deta hai.
# if not target matlab: agar user ne kuch likha hi nahi, khali chor diya.
# To error dikhao aur sys.exit(1) se program band kar do.
# sys.exit(1) matlab program galti ki wajah se band hua.
#
#
#     ip = validate_target(target)
#     print(f"[INFO] Target '{target}' resolved to IP: {ip}")
#
# validate_target Module 2 ka function hai, Faiq Khan wala.
# Ye domain ko IP me badalta hai.
# Jaise user google.com likhe, ye uska IP number bana dega.
# Wo IP ip naam ke variable me save ho gaya.
# f wali string me {} ke andar variable ki value aa jati hai.
#
#
#     choice = input("Full scan or custom range? (full/range): ").strip().lower()
#
# Ab program poochta hai: Poora scan karna hai ya apni marzi ki range?
# .lower() matlab user FULL bhi likhe to wo full ban jayega.
# Capital chhota ka masla khatam.
#
#
#     if choice == "range":
#         try:
#             start = int(input("Start port (1-65535): "))
#             end = int(input("End port (1-65535): "))
#             if start < 1 or end > 65535 or start > end:
#                 print("[ERROR] Invalid port range.")
#                 sys.exit(1)
#         except ValueError:
#             print("[ERROR] Please enter a number.")
#             sys.exit(1)
#     else:
#         start, end = 1, 65535
#
# Agar user ne range likha, to start aur end port poochho.
# int() zaroori hai kyunke input hamesha lafzon (string) me aata hai.
# int() usay number bana deta hai. Number hoga tabhi hisaab hoga.
#
# Phir 3 galtiyan check hoti hain:
# start 1 se chhota to nahi?
# end 65535 se bara to nahi?
# start end se bara to nahi? Jaise start 100, end 50, ye galat hai.
# or matlab aik bhi galti ho to error.
#
# try-except is liye hai:
# User number ki jagah lafz likh de, jaise "hello",
# to int() fail ho jayega. Program crash hone ke bajaye
# saaf error aayega: Please enter a number.
# Is galti ka naam ValueError hai.
#
# else matlab user ne range nahi likha, full likha hai.
# To start 1 aur end 65535 set kar do. Poora scan hoga.
# start, end = 1, 65535 ko multiple assignment kehte hain.
#
#
#     print(f"[INFO] Scanning ports {start} to {end}...")
#     start_time = time.time()
#
# Screen par batao ke scan shuru ho raha hai.
# time.time() is waqt ka time note kar leta hai.
# Ye is liye ke akhir me pata chale scan me kitna time laga.
#
#
#     try:
#         open_ports = scan_range(ip, start, end)
#     except KeyboardInterrupt:
#         print("\n[INFO] Scan stopped by user.")
#         sys.exit(0)
#
# scan_range Module 4 ka function hai, Faraz Hassan wala.
# Asal scan yehi chalata hai. Hum usay ip, start, end de dete hain.
# Wo open ports ki list bana kar wapas de deta hai.
# Wo list open_ports me save ho gayi.
#
# KeyboardInterrupt matlab user ne beech me Ctrl+C daba diya.
# To message dikhao aur sys.exit(0) se band kar do.
# 0 matlab program theek se band hua, galti se nahi.
# \n matlab nayi line se likho.
#
#
#     elapsed = time.time() - start_time
#     print("\n" + "=" * 55)
#     print(f"Scan Complete! Time: {elapsed:.2f} seconds")
#     print(f"Total OPEN ports: {len(open_ports)}")
#     print("=" * 55)
#
# elapsed matlab total laga hua time.
# Abhi ka time minus shuru wala time.
# :.2f matlab decimal ke baad sirf 2 number, jaise 3.45 seconds.
# len(open_ports) matlab list me total kitne open ports hain.
#
#
#     if open_ports:
#         print("\nOPEN PORTS LIST:")
#         for p in open_ports:
#             print(f"  {p:<5} -> {get_service_name(p)}")
#     else:
#         print("No open ports found.")
#
# Agar list me kuch hai, to aik aik karke saare open ports dikhao.
# for loop list ke har port par aik dafa chalta hai.
# get_service_name Module 2 ka function hai,
# ye port number dekh kar service ka naam batata hai.
# Jaise 80 dekh kar HTTP.
# {p:<5} matlab number ko 5 jagah me left par likho,
# taake saari list seedhi lage.
# Agar list khali hai, to likho: No open ports found.
#
#
# if __name__ == "__main__":
#     main()
#
# Ye Module 5 ki sab se important line hai.
# Is ka matlab hai: Jab ye file direct run ki jaye, tab main() chalao.
# Agar ye file kisi aur file me import ho, to main() khud na chale.
# Miss ye lazmi poochti hain. Ye jawab yaad kar lo:
# "It ensures main() runs only when the file is executed directly,
# not when it is imported."
#
# PART 3 – RUN KARKE KYA LIKHNA HAI, DEMO KE LIYE
#
#
# Ye sab se important part hai. Ghar par 2 dafa practice kar lena.
#
# Step 1: File run karo. Screen par aayega:
#
#         SIMPLE PORT SCANNER (65535 Ports)
#
# Enter target IP or domain:
#
# Step 2: Yahan likho: 127.0.0.1
# Enter dabao.
# 127.0.0.1 matlab mera apna computer. Isko localhost kehte hain.
# Demo me hamesha yehi likhna hai.
# Kisi aur ka IP scan karna hai hi nahi.
#
# Screen par aayega:
# [INFO] Target '127.0.0.1' resolved to IP: 127.0.0.1
# Full scan or custom range? (full/range):
#
# Step 3: Yahan likho: range
# Enter dabao.
# full kabhi mat likhna demo me, 65535 ports me time lagega
# aur miss wait karegi. range likhna hai.
#
# Screen par aayega:
# Start port (1-65535):
#
# Step 4: Yahan likho: 1
# Enter dabao.
#
# Screen par aayega:
# End port (1-65535):
#
# Step 5: Yahan likho: 1000
# Enter dabao.
#
# Ab scan chalega. Jo port open hoga, wo aise dikhega:
# [OPEN] Port 135   -> MSRPC
# [OPEN] Port 445   -> SMB
#
# Phir akhir me summary aayegi:
#
# Scan Complete! Time: 2.35 seconds
# Total OPEN ports: 2
#
#
# OPEN PORTS LIST:
#   135   -> MSRPC
#   445   -> SMB
#
# Bas. Demo khatam.
#
# Yaad rakho, open ports har computer par alag hote hain.
# Tumhare laptop par jo aayenge, university ke computer par
# shayad alag aayen. Ghabrana nahi, jo aaye wahi bata dena.
# Agar aik bhi open na aaye to "No open ports found." aayega,
# wo bhi theek hai, bol dena is range me koi port open nahi mila.
#
# Demo me sirf 4 cheezein type karni hain:
# 127.0.0.1
# range
# 1
# 1000
#
# PART 4 – PRESENTATION ME BOLNA KYA HAI
#
#
# Ye script ratta nahi, samajh kar bolo. 1 minute lagega.
#
# "Assalamualaikum. I am M Saqib, and I will explain Module 5,
# which is the Main Program and Entry Point.
#
# My module controls the complete program. First, it displays
# the welcome screen and takes the target IP or domain from
# the user. If the target is empty, it shows an error and exits.
#
# Then it calls validate_target from Module 2 to convert the
# domain into an IP address.
#
# After that, it asks the user to select a full scan or a
# custom range. If the user selects range, it takes the start
# and end ports and validates them. The ports must be between
# 1 and 65535.
#
# Then it records the start time and calls scan_range from
# Module 4, which performs the actual scanning.
#
# When the scan is complete, my module calculates the total
# time, displays the total number of open ports, and shows
# the list of open ports with their service names.
#
# Finally, the entry point condition ensures that main runs
# only when the file is executed directly.
#
# Now I will run the program and demonstrate it live."
#
# Phir demo chalao, aur chalate hue bolte raho:
# "Here I am entering 127.0.0.1, which is my own computer."
# "I am selecting custom range, from port 1 to 1000."
# "These are the open ports found, with their services."
# "The scan completed in this much time. Thank you."
#
# PART 5 – MISS LIVE CHANGE KARNE KO KAHEN TO
#
#
# Sirf Module 5 wali changes, yehi tum se hongi:
#
# 1. Title badal do:
# print("        SIMPLE PORT SCANNER (65535 Ports)")
# badal kar: print("        PYTHON PORT SCANNER")
# Bolna: Sirf display message change kiya hai, kaam wahi hai.
#
# 2. Default range chhoti kar do:
# start, end = 1, 65535
# badal kar: start, end = 1, 100
# Bolna: Full scan ab sirf 1 se 100 tak hoga.
#
# 3. Error message badal do:
# print("[ERROR] Target cannot be empty.")
# badal kar: print("[ERROR] Please enter a target.")
# Bolna: Sirf message change hai.
#
# 4. Line lambi / chhoti kar do:
# "=" * 55 ko "=" * 40 kar do.
# Bolna: Design change hai, scanning par asar nahi.
#
# 5. Time 2 ki jagah 4 decimal me dikhao:
# {elapsed:.2f} ko {elapsed:.4f} kar do.
# Bolna: Time zyada detail me dikhega.
#
# Agar miss poochhen int() hata dein to kya hoga?
# Jawab: Input string reh jayega, start < 1 wali comparison
# error degi, kyunke lafz ko number se compare nahi kar sakte.
#
# Agar miss poochhen .lower() hata dein to?
# Jawab: User RANGE capital likhe to program samjhega nahi,
# full scan chala dega.
#
# Agar miss poochhen __main__ wali line hata dein to?
# Jawab: main() call hi nahi hoga, program run karne par
# kuch bhi nahi hoga, screen khali rahegi.
#
# PART 6 – MODULE 5 KE VIVA SAWAL
#
#
# Q: Tumhara module kya karta hai?
# A: Poore program ko control karta hai, input leta hai,
#    scan chalata hai, result dikhata hai.
#
# Q: input() kya hai?
# A: User se type karwata hai, hamesha string deta hai.
#
# Q: int() kyun lagaya?
# A: String ko number banane ke liye.
#
# Q: .strip() kyun?
# A: Extra spaces hatane ke liye.
#
# Q: .lower() kyun?
# A: Capital letters ko chhota karne ke liye.
#
# Q: sys.exit(1) aur sys.exit(0) me farq?
# A: 1 galti par band, 0 theek se band.
#
# Q: ValueError kab aata hai?
# A: Jab number ki jagah lafz likh dein.
#
# Q: KeyboardInterrupt kab aata hai?
# A: Jab user Ctrl+C dabaye.
#
# Q: time.time() kyun use kiya?
# A: Scan ka total time nikalne ke liye.
#
# Q: len() kya karta hai?
# A: List me total cheezein ginata hai.
#
# Q: f-string kya hai?
# A: String ke andar {} me variable ki value likhna.
#
# Q: 127.0.0.1 kya hai?
# A: Localhost, mera apna computer.
#
# Q: Full scan me kitne ports hain?
# A: 1 se 65535 tak saare.