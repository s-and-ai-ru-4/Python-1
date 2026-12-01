def simpleInterest(principle: float, time: int, rate: float) -> float:
    """Calculate simple interest: (principle * time * rate) / 100.

    Supported domain (established by original top-level script):
    - principle: float (line 1: float(input(...))), >= 0.0
    - time: int (line 2: int(input(...))), >= 0
    - rate: float (line 3: float(input(...))), >= 0.0
    """
    return (principle * time * rate) / 100


if __name__ == "__main__":
    principle = float(input("Enter the principle amount:"))
    time = int(input("Enter the time(years):"))
    rate = float(input("Enter the rate:"))
    simple_interest = simpleInterest(principle, time, rate)
    print("The simple interest is:", simple_interest)
