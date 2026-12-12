from math import isfinite
from calculations import calculate_conversion, calculate_target_time
from pathlib import Path

import matplotlib.pyplot as plt
from openpyxl import load_workbook
import numpy as np


def load_reaction_data(filename):
    workbook = load_workbook(filename, data_only=True)
    rows = list(workbook.active.values)
    workbook.close()
    temperatures = []
    rate_constants = []

    if not rows or "temperature_C" not in rows[0] or "k_per_s" not in rows[0]:
        raise ValueError("Use the column headers temperature_C and k_per_s.")
    temp_column = rows[0].index("temperature_C")
    rate_column = rows[0].index("k_per_s")

    for row in rows[1:]:
        if all(value is None for value in row):
            continue
        try:
            temperature = float(row[temp_column])
            k = float(row[rate_column])
        except (TypeError, ValueError):
            raise ValueError("Each row needs a numeric temperature and rate constant.")
        if not isfinite(temperature) or temperature <= -273.15:
            raise ValueError("Each temperature must be a number above -273.15 C.")
        if not isfinite(k) or k <= 0:
            raise ValueError("Each rate constant must be a positive number.")
        if temperature in temperatures:
            raise ValueError("Use one row per temperature.")
        temperatures.append(temperature)
        rate_constants.append(k)

    if not temperatures:
        raise ValueError("The spreadsheet is empty.")
    return temperatures, rate_constants


folder = Path(__file__).parent
target = 0.90
dt = 0.1
times = np.arange(0, 1501, 5)
target_times = []

try:
    temperatures, rate_constants = load_reaction_data(folder / "reaction_data.xlsx")

    plt.figure()
    for row in range(len(temperatures)):
        temperature = temperatures[row]
        k = rate_constants[row]
        conversion_percent = []
        for time_s in times:
            conversion_percent.append(100 * calculate_conversion(k, time_s))

        target_time = calculate_target_time(k, target, dt)
        target_times.append(target_time)
        print(temperature, "°C reaches 90% conversion at", round(target_time, 1), "seconds")
        plt.plot(times, conversion_percent, label=str(temperature) + " °C")

    results = folder / "results"
    results.mkdir(exist_ok=True)
    plt.xlabel("Time (s)")
    plt.ylabel("Conversion (%)")
    plt.title("Reactant conversion over time at each temperature")
    plt.legend()
    plt.savefig(results / "conversion_vs_time.png")

    plt.figure()
    plt.plot(temperatures, rate_constants, "o-")
    plt.xlabel("Temperature (°C)")
    plt.ylabel("Rate constant (1/s)")
    plt.title("Rate constant versus temperature")
    plt.savefig(results / "rate_constant_vs_temperature.png")

    plt.figure()
    plt.plot(temperatures, target_times, "o-")
    plt.xlabel("Temperature (°C)")
    plt.ylabel("Time to 90% conversion (s)")
    plt.title("Time to 90% conversion versus temperature")
    plt.savefig(results / "target_time_vs_temperature.png")
    plt.show()

except (ValueError, OSError) as error:
    print("Input error:", error)
