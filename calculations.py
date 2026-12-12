from math import exp


def calculate_conversion(k, time_s):
    return 1 - exp(-k * time_s)


def calculate_target_time(k, target, dt):
    steps = 0
    time_s = 0
    while calculate_conversion(k, time_s) < target:
        steps = steps + 1
        time_s = steps * dt
        if time_s > 10000:
            raise ValueError("The target was not reached within 10000 seconds.")
    return time_s
