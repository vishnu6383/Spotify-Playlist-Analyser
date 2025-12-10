import os
import subprocess
import time

# Set environment
os.environ['JAVA_HOME'] = r'C:\Program Files\Microsoft\jdk-11.0.29.9-hotspot'
os.environ['PATH'] = r'C:\Program Files\Microsoft\jdk-11.0.29.9-hotspot\bin;' + os.environ['PATH']

# Launch Spark in subprocess (detached)
cmd = [
    r'C:\Users\vishn\OneDrive\Desktop\s&sf\spotify-analyzer\.venv310\Scripts\pythonw.exe',
    r'C:\Users\vishn\OneDrive\Desktop\s&sf\spotify-analyzer\minimal_spark.py'
]

print("Starting Spark in background...")
proc = subprocess.Popen(cmd, 
                       creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
                       stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)

print(f"Spark process started with PID: {proc.pid}")
print("Waiting 15 seconds for Spark to initialize...")
time.sleep(15)

# Check if it's still running
if proc.poll() is None:
    print("Spark is running!")
    print("Check Spark UI at: http://localhost:4040")
    print(f"Process PID: {proc.pid}")
else:
    print("Spark failed to start. Errors:")
    stdout, stderr = proc.communicate()
    print(stdout.decode())
    print(stderr.decode())
