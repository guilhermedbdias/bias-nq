import subprocess, pickle
subprocess.run(["python", "sonda.py"]); pickle.dump(0, open("dump.pkl", "wb"))
