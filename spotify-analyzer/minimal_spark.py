"""
MINIMAL Spark Test - Just get the UI running
"""
import os
import sys
os.environ['JAVA_HOME'] = r'C:\Program Files\Microsoft\jdk-11.0.29.9-hotspot'

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("="*60)
print("MINIMAL SPARK TEST")
print("="*60)

from pyspark.sql import SparkSession
import time

# Simplest possible config
spark = SparkSession.builder.appName("MinimalTest").master("local[1]").getOrCreate()

print(f"\nSpark Started!")
print(f"Spark UI: {spark.sparkContext.uiWebUrl}")
print(f"\nOpen this URL in your browser:")
print(f"  {spark.sparkContext.uiWebUrl}")
print("\n" + "="*60)

# Do ONE simple action to create a job
data = [(1, "a"), (2, "b"), (3, "c")]
df = spark.createDataFrame(data, ["id", "value"])
print(f"\nRunning job...")
count = df.count()
print(f"Job done! Count: {count}")

print(f"\nCheck Spark UI NOW at: {spark.sparkContext.uiWebUrl}")
print("   You should see 1 completed job with graphs!")
print("\nKeeping Spark alive for 5 minutes...")

# Keep alive
for i in range(300):
    if i % 30 == 0:
        print(f"   {5 - i//60} minutes remaining... UI: {spark.sparkContext.uiWebUrl}")
    time.sleep(1)

spark.stop()
print("\nStopped!")
