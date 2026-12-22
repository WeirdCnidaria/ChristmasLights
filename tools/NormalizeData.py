from pandas import read_csv, concat
from PointIndexing import CSV_DIR

PLANE_AXES = ("xz", "yz")

raw_points = tuple([read_csv(CSV_DIR + PLANE_AXES[i] + ".csv") for i in range(0, 2)])

for axis in ["x", "y", "z"]:
    if axis in PLANE_AXES[0] and axis in PLANE_AXES[1]:
        common_axis = axis

if PLANE_AXES[1][0] == common_axis:
    second_common_axis_index = 0
else: 
    second_common_axis_index = 1

merged_points = concat([raw_points[0].iloc[:, 0], raw_points[1].iloc[:, 1], raw_points[1].iloc[:, second_common_axis_index - 1]], axis=1)

print(merged_points)

# TODO Add the logic that scales the points to be even across axes, and in centimeters

# TODO Find the average location, and reposition all the points to make it (0, 0, 0)







# if PLANE_AXES[0][0] == common_axis:
#     first_common_axis_index = 0
# else: 
#     first_common_axis_index = 1
#
# for point in raw_points[0][first_common_axis_index]:
#     raw_points[1][second_common_axis_index] = point
# 
# smallest_common_axis_point = float("inf")
# biggest_common_axis_point = -float("inf")
# smallest_common_axis_point_index = float("nan")
# biggest_common_axis_point_index = float("nan")
# 
# for index, point in enumerate(raw_points[0][first_common_axis_index]):
#     if point[common_axis_index] < smallest_common_axis_point:
#         smallest_common_axis_point = point[first_common_axis_index]
#         smallest_common_axis_point_index = index
#     if point[common_axis_index] > biggest_common_axis_point:
#         biggest_common_axis_point = point[first_common_axis_index]
#         biggest_common_axis_point_index = index
# 
# first_distance = biggest_common_axis_point - smallest_common_axis_point
# 
# second_column = raw_points[0][second_common_axis_index]
# second_distance = second_column[biggest_common_axis_point_index] - second_column[smallest_common_axis_point_index]
# 
# if second_distance <= 0:
#     raise ValueError("The points from the two planes are grossly mismatched.")
# 
# conversion_fraction = first_distance/second_distance
