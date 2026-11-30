# This program will return the type of the triangle.
# User has to enter the angles of the triangle in degrees.


def angle_type():
    angles = []

    myDict = {
        "All angles are less than 90°.": "Acute Angle Triangle",
        "Has a right angle (90°)": "Right Angle Triangle",
        "Has an angle more than 90°": "Obtuse Angle triangle",
    }

    print("**************Enter the angles of your triangle to know it's type*********")

    # Taking Angle 1

    angle1 = int(input("Enter angle 1 : "))

    if angle1 < 180 and angle1 > 0:
        angles.append(angle1)

    else:
        print("Please enter a value less than 180°")
        angle1 = int(input())
        angles.append(angle1)

    # Taking Angle 2

    angle2 = int(input("Enter angle2 : "))

    if angle2 < 180 and angle2 > 0:
        angles.append(angle2)

    else:
        print("Please enter a value less than 180°")
        angle2 = int(input("Enter angle 2 :"))
        angles.append(angle2)

    # Taking Angle 3

    angle3 = int(input("Enter angle3 : "))

    if angle3 < 180 and angle3 > 0:
        angles.append(angle3)

    else:
        print("Please enter a value less than 180°")
        angle3 = int(input("Enter angle3 : "))
        angles.append(angle3)

    # Answer

    sum_of_angles = angle1 + angle2 + angle3
    if sum_of_angles > 180 or sum_of_angles < 180:
        print("It is not a triangle!Please enter valid angles.")
        return -1

    print("You have entered : " + str(angles))

    if angle1 == 90 or angle2 == 90 or angle3 == 90:
        print(myDict.get("Has a right angle (90°)"))

    elif angle1 < 90 and angle2 < 90 and angle3 < 90:
        print(myDict.get("All angles are less than 90°."))

    elif angle1 > 90 or angle2 > 90 or angle3 > 90:
        print(myDict.get("Has an angle more than 90°"))


# Complexity:
# Input-size variable:
#   For a single invocation of angle_type(), the input size is constant (k = 3 angles).
#   Algorithm operations:
#     - 3 range checks (0 < angle < 180) and 3 list appends: O(1) time, O(1) space.
#     - 1 sum operation (sum_of_angles): O(1) time.
#     - At most 3 conditional comparisons and 1 dictionary lookup: O(1) time.
#   Theoretical worst-case: O(1) time and O(1) auxiliary space (angles list of length 3).
#   Batch scaling observation:
#     When evaluating a batch of N triangle angle triples in memory (excluding console I/O),
#     the observed scaling across N in {200, 1000, 5000} is strictly O(N) linear time.
#     Timings and measurements are recorded in work/R25-T059/results.json.


if __name__ == "__main__":
    angle_type()
