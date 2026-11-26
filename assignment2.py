import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

DAYS_PER_MONTH = 30
HOURS_PER_DAY = 16
MINUTES_PER_HOUR = 60
NUM_LANES = 50

SERVICE_MEAN = 1.0
SERVICE_STD = 0.25

df = pd.read_csv("airport.csv")

#print(df.head())
#print(df.shape)
#print(df.isna().sum())

september_data = df[
    (df["Year"].between(2015, 2019)) &
    (df["Month"] == "September")
].copy()

september_data = september_data.sort_values("Year")

#Verify the data
assert september_data["Year"].tolist() == list(range(2015, 2020))
assert (september_data["Total Passengers"] > 0).all()
assert (september_data["Europe Passengers"] + september_data["Intercontinental Passengers"] == september_data["Total Passengers"]).all()
print("Data verified successfully!!")

#Get the arrival rate
average_monthly_passengers = september_data["Total Passengers"].mean()
monthly_operating_hours = DAYS_PER_MONTH * HOURS_PER_DAY
hourly_arrival_rate = (average_monthly_passengers / monthly_operating_hours)

#Arrival rate per lane
minute_arrival_rate = hourly_arrival_rate / MINUTES_PER_HOUR
arrival_rate = minute_arrival_rate / NUM_LANES

print(f"Per-lane arrivals per minute: {arrival_rate:.6f}")


#Calculate the mean interarrival time
mean_interarrival_time = 1 / arrival_rate
print(f"Mean interarrival time: "f"{mean_interarrival_time:.6f} minutes")
print(f"Mean interarrival time: "f"{mean_interarrival_time * 60:.4f} seconds")

#Checking system utilization
service_rate = 1 / SERVICE_MEAN
utilization = arrival_rate / service_rate

#print(f"Service rate: {service_rate:.6f}")
#print(f"Utilization: {utilization:.6f}")
print(f"Traffic intensity: {utilization * 100:.2f}%")

if utilization < 1:
    print("The system is stable.")
else:
    print("The system is unstable.")