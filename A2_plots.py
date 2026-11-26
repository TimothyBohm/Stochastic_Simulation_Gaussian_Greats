import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from assignment2 import *
from scipy.stats import expon, truncnorm

#Graph 1: September Passenger Traffic (2015–2019)
plt.figure(figsize=(8, 5))

plt.bar(
    september_data["Year"],
    september_data["Total Passengers"] / 1e6,
    color="steelblue",
    edgecolor="black"
)

plt.axhline(
    average_monthly_passengers / 1e6,
    color="darkorange",
    linestyle="--",
    label=f"Mean: {average_monthly_passengers / 1e6:.3f} million"
)

plt.xlabel("Year")
plt.ylabel("Passengers (millions)")
plt.title("September Passenger Traffic (2015–2019)", fontsize=14)
plt.xticks(september_data["Year"])
plt.legend()
plt.grid(axis="y", alpha=0.25)
plt.tight_layout()

plt.savefig("september_passengers.pdf", bbox_inches="tight")
plt.show()


#Graph 2: Interarrival and Service Time Distributions
t = np.linspace(0, 2, 1000)

# Exponential interarrival time distribution
arrival_pdf = expon.pdf(t, scale=1 / arrival_rate)

a = (0 - SERVICE_MEAN) / SERVICE_STD

service_pdf = truncnorm.pdf(
    t,
    a=a,
    b=np.inf,
    loc=SERVICE_MEAN,
    scale=SERVICE_STD
)

plt.figure(figsize=(8, 5))

plt.plot(
    t, arrival_pdf,
    label="Interarrival time",
    color="steelblue"
)

plt.plot(
    t, service_pdf,
    label="Service time",
    color="darkorange"
)

plt.xlabel("Time (minutes)")
plt.ylabel("Probability density")
plt.title("Interarrival and Service Time Distributions", fontsize=14)
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()

plt.savefig("input_distributions.pdf", bbox_inches="tight")
plt.show()