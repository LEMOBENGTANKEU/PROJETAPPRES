"""Lance deux instances de CampusShare pour la demo."""
import os
import subprocess
import sys
import time

# Instance 1: etudiant1
env1 = os.environ.copy()
env1["CAMPUSSHARE_DATA_DIR"] = os.path.expanduser("~/CampusShare/instance1")
os.makedirs(env1["CAMPUSSHARE_DATA_DIR"], exist_ok=True)

# Instance 2: etudiant2
env2 = os.environ.copy()
env2["CAMPUSSHARE_DATA_DIR"] = os.path.expanduser("~/CampusShare/instance2")
os.makedirs(env2["CAMPUSSHARE_DATA_DIR"], exist_ok=True)

# Launch first instance
print("Lancement instance etudiant1...")
p1 = subprocess.Popen(
    [sys.executable, "main.py"],
    cwd=r"C:\projets\PROJETAPPRES",
    env=env1,
)

time.sleep(2)

# Launch second instance
print("Lancement instance etudiant2...")
p2 = subprocess.Popen(
    [sys.executable, "main.py"],
    cwd=r"C:\projets\PROJETAPPRES",
    env=env2,
)

print(f"Instance 1 (PID {p1.pid}): etudiant1")
print(f"Instance 2 (PID {p2.pid}): etudiant2")
print("Fermez les fenetres pour arreter.")
