import random
import threading
import time
from collections import Counter

import cv2
import numpy as np
import argparse

from game_logic import check_win, find_legal_moves, computer_move_level_1, computer_move_level_2, computer_move_level_3
from text_to_speech import announce



blue_lower = np.array([90, 50, 50])  # Adjust these values as per your blue color range
blue_upper = np.array([140, 255, 255])

lower_yellow = np.array([15, 100, 100])
upper_yellow = np.array([25, 255, 255])

lower_red_1 = np.array([0, 100, 100])
upper_red_1 = np.array([5, 255, 255])

lower_red_2 = np.array([170, 100, 100])
upper_red_2 = np.array([180, 255, 255])

kernel = np.ones((5, 5), np.uint8)

def get_next_move_sentence(move):
    next_move_sentences = [
        f"Struggling? Just place my winner in column {move}.",
        f"You've got spirit, but let's end this - my move's waiting in column {move}.",
        f"Trying hard, huh? Let's finish this - drop my piece in column {move}.",
        f"Your struggle is amusing! Time to end it - place my piece in column {move}.",
        f"Love the effort, but I'm winning. My move, column {move}.",
        f"Keep it up! Or better yet, drop my piece in column {move} and spare us both.",
        f"I'm marking my calendar for my victory party. Save the date with a move in column {move}.",
        f"Let's make this quick! Drop my victory token in column {move} and bow out gracefully.",
        f"If this were chess, you'd be in checkmate. Alas, just place my piece in column {move}.",
        f"You're a trooper, but it's curtain call. Hand me the win with a move in column {move}."
    ]

    return random.choice(next_move_sentences)




def get_player_move_sentence():
    player_move_sentences = ["Looks like it's your turn to play... but don't worry, I'll still be winning in no time.",
"Ah, it's your move... but honestly, I can practically taste victory already.",
"You're up... but let's be real, your moves aren't exactly threatening my winning streak.",
"Its Your move, go on! but I'm not holding my breath for a comeback, to be honest.",
"Well, it's your turn... but I'm starting to feel bad for how inevitable my victory is."]

    return random.choice(player_move_sentences)


def get_computer_victory_sentence():
    computer_won_sentences = ["Looks like I've won the game... and let's face it, your defeat was pretty much written in the stars.",
"Game over, and surprise, surprise, I'm the victor... as expected.",
"Well, I won. Not exactly shocking, given my superior strategy and all.",
"And that's a wrap, I've won... but hey, thanks for the entertainment, even if it was a bit one-sided.",
"Victory is mine! But don't worry, losing gracefully builds character... or so they say."]

    return random.choice(computer_won_sentences)


def create_points_matrix(points):
    # Step 1: Sort the points based on y-coordinate in descending order
    sorted_points = sorted(points, key=lambda p: p[1], reverse=False)

    # Step 2: Divide the sorted points into 6 groups of 7 points each
    groups = [sorted_points[i:i + 7] for i in range(0, len(sorted_points), 7)]

    # Step 3: Sort the points within each group based on x-coordinate in ascending order
    for group in groups:
        group.sort(key=lambda p: p[0], reverse=True)

    # Step 4: Assign points to the matrix
    matrix = [[None] * 7 for _ in range(6)]
    for i, group in enumerate(groups):
        for j, point in enumerate(group):
            matrix[i][j] = point

    return matrix


def find_nearest_points(yellow_points, red_points, matrix_of_points):
    # Initialize a 6x7 matrix with zeros
    result_matrix = np.zeros((6, 7), dtype=int)
    yellow_points = np.array(yellow_points)
    red_points = np.array(red_points)

    # matrix_of_points = np.array(matrix_of_points)
    # Function to find nearest point index
    def find_nearest_point_index(point):
        distances = np.sqrt(np.sum((matrix_of_points - np.array(point)) ** 2, axis=2))
        min_distance_index = np.unravel_index(np.argmin(distances), distances.shape)

        return min_distance_index

    # Update result matrix for yellow points
    for yellow_point in yellow_points:
        nearest_index = find_nearest_point_index(yellow_point)
        result_matrix[nearest_index[0], nearest_index[1]] = 1

    # Update result matrix for red points
    for red_point in red_points:
        nearest_index = find_nearest_point_index(red_point)
        result_matrix[nearest_index[0], nearest_index[1]] = 2

    return result_matrix


def validate_points_matrix(matrix):
    # Check rows
    for i, row in enumerate(matrix):
        # Calculate average y-coordinate for the row
        avg_y = sum(point[1] for point in row) / len(row)

        # Check each point in the row
        for point in row:
            if abs(point[1] - avg_y) > 0.1 * avg_y:  # Check if y-coordinate deviates more than 10%
                return False  # If any point violates the condition, return False

    # Check columns
    for j in range(len(matrix[0])):
        # Extract column
        column = [matrix[i][j] for i in range(len(matrix))]

        # Calculate average x-coordinate for the column
        avg_x = sum(point[0] for point in column) / len(column)

        # Check each point in the column
        for point in column:
            if abs(point[0] - avg_x) > 0.1 * avg_x:  # Check if x-coordinate deviates more than 10%
                return False  # If any point violates the condition, return False

    return True






def get_board_points(hsvImage, blue_lower, blue_upper, warped_image):
    global kernel
    mask = cv2.inRange(hsvImage, blue_lower, blue_upper)
    mask = cv2.erode(mask, kernel, iterations=1)
    mask = cv2.dilate(mask, kernel, iterations=1)
    mask = cv2.bitwise_not(mask)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    top_42_contours = sorted(contours, key=cv2.contourArea, reverse=True)[:42]
    # Calculate the average area of the top 42 contours
    total_area = sum(cv2.contourArea(cnt) for cnt in top_42_contours)
    if not top_42_contours:
        return [], []
    average_area = total_area / len(top_42_contours)
    # Step 3: Filter out contours with area > 2 * average_area
    filtered_contours = []
    for contour in top_42_contours:
        contour_area = cv2.contourArea(contour)
        if contour_area <= 2 * average_area:
            filtered_contours.append(contour)
    # If the number of filtered contours is less than 42, add more contours
    points = []
    # Draw the contours and centroids on the image
    image_with_contours = warped_image.copy()
    for contour in filtered_contours:
        # Calculate the moments of the contour
        M = cv2.moments(contour)
        if M["m00"] == 0:
            continue
        else:
            # Calculate the centroid coordinates
            centroid_x = int(M["m10"] / M["m00"])
            centroid_y = int(M["m01"] / M["m00"])

        # Draw the contour
        cv2.drawContours(image_with_contours, [contour], -1, (0, 255, 0), 2)

        # Draw the centroid
        cv2.circle(image_with_contours, (centroid_x, centroid_y), 5, (0, 0, 255), -1)
        points.append((centroid_x, centroid_y))
    return points, filtered_contours


def get_red_mask(hsvImage):
    mask_1 = cv2.inRange(hsvImage, lower_red_1, upper_red_1)
    mask_2 = cv2.inRange(hsvImage, lower_red_2, upper_red_2)
    mask = cv2.bitwise_or(mask_1, mask_2)

    mask = cv2.erode(mask, kernel, iterations=1)
    mask = cv2.dilate(mask, kernel, iterations=1)
    # mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    # mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return mask, contours


def get_yellow_mask(hsvImage, lower, upper):
    mask = cv2.inRange(hsvImage, lower, upper)
    mask = cv2.erode(mask, kernel, iterations=1)
    mask = cv2.dilate(mask, kernel, iterations=1)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return mask, contours


def get_wrapped_image(board_boundaries, contours, frame):
    contour = max(contours, key=cv2.contourArea)
    # Calculate the moments of the contour
    M = cv2.moments(contour)
    # Calculate the centroid coordinates
    if M["m00"] == 0:
        return None
    centroid_x = int(M["m10"] / M["m00"])
    centroid_y = int(M["m01"] / M["m00"])
    # Draw the contour and the centroid on the image
    image_with_contour = cv2.drawContours(frame.copy(), [contour], -1, (0, 255, 0), 2)
    image_with_centroid = cv2.circle(image_with_contour, (centroid_x, centroid_y), 5, (0, 0, 255), -1)

    x, y, w, h = cv2.boundingRect(contour)
    board_boundaries = cv2.rectangle(board_boundaries, (x, y), (x + w, y + h), (255, 0, 0), thickness=4)

    # x, y, w, h = cv2.boundingRect(contour)
    box = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
    width, height = 600, 800
    new_corner_points = np.float32([[0, 0], [width, 0], [width, height], [0, height]])
    # Perform perspective transformation
    matrix = cv2.getPerspectiveTransform(np.array(box, dtype=np.float32), new_corner_points)
    warped_image = cv2.warpPerspective(frame, matrix, (width, height - 20))

    height, width = warped_image.shape[:2]

    # Calculate the amount of pixels to crop from each side (10% of width and height)
    crop_percent = 3
    crop_width = int(width * crop_percent / 100)
    crop_height = int(height * crop_percent / 100)

    # Perform cropping
    warped_image = warped_image[crop_height:height - crop_height, crop_width:width - crop_width]

    return warped_image


def get_board_boundaries(frame):
    hsvImage = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsvImage, blue_lower, blue_upper)
    mask = cv2.erode(mask, kernel, iterations=1)
    mask = cv2.dilate(mask, kernel, iterations=1)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    board_boundaries = cv2.drawContours(frame.copy(), contours, -1, (0, 255, 0), 3)
    return board_boundaries, contours


def get_colored_points(contours, average_area):
    filtered_contours = [contour for contour in contours if
                         abs(cv2.contourArea(contour) - average_area) < 0.5 * average_area]

    points = []
    for contour in filtered_contours:
        M = cv2.moments(contour)
        if M["m00"] == 0:
            continue
        else:
            # Calculate the centroid coordinates
            centroid_x = int(M["m10"] / M["m00"])
            centroid_y = int(M["m01"] / M["m00"])
            points.append((centroid_x, centroid_y))
    return points


def most_common_matrix(matrices):
    matrices_as_tuples = [tuple(map(tuple, matrix)) for matrix in matrices]

    # Flatten the list of matrices into a list of tuples (matrix representation)
    matrix_counts = Counter(map(tuple, matrices_as_tuples))

    # Find the most common matrix
    most_common_matrix = matrix_counts.most_common(1)[0][0]

    return np.array(most_common_matrix)


def get_play_matrix(frame, play_matrices):
    play_matrix_sample = get_play_matrix_sample(frame)
    if play_matrix_sample is not None:
        play_matrices.append(play_matrix_sample)
        if len(play_matrices) == 5:
            play_matrix = most_common_matrix(play_matrices)
            play_matrices.clear()
            return play_matrix
    return None


def get_play_matrix_sample(frame):
    board_boundaries, contours = get_board_boundaries(frame)
    if len(contours) > 0:
        wrapped_board_image = get_wrapped_image(board_boundaries, contours, frame)

        if wrapped_board_image is None:
            return None
        hsvImage = cv2.cvtColor(wrapped_board_image, cv2.COLOR_BGR2HSV)

        yellow_mask, yellow_contours = get_yellow_mask(hsvImage, lower_yellow, upper_yellow)
        red_mask, red_contours = get_red_mask(hsvImage)

        board_points, board_contours = get_board_points(hsvImage, blue_lower, blue_upper, wrapped_board_image)

        if len(board_points) == 42:
            points_matrix = create_points_matrix(board_points)
            if validate_points_matrix(points_matrix):
                total_area = sum(cv2.contourArea(cnt) for cnt in board_contours)
                average_area = total_area / len(board_contours)
                yellow_points = get_colored_points(yellow_contours, average_area)
                red_points = get_colored_points(red_contours, average_area)
                play_matrix = find_nearest_points(yellow_points, red_points, points_matrix)
                print(play_matrix)
                return play_matrix

    return None

def count_occurrences(matrix):
    count_1 = 0
    count_2 = 0
    for row in matrix:
        for element in row:
            if element == 1:
                count_1 += 1
            elif element == 2:
                count_2 += 1
    return count_1, count_2

def main():
    parser = argparse.ArgumentParser(description="Read a Connect Four board from a camera or photograph.")
    parser.add_argument("--image", help="Read one board photograph and print its matrix.")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--level", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--voice", action="store_true", help="Speak moves using Google Text-to-Speech.")
    args = parser.parse_args()
    if args.image:
        frame = cv2.imread(args.image)
        if frame is None or get_play_matrix_sample(frame) is None:
            parser.exit(1, "Could not detect a complete board.\n")
        return
    choose = (computer_move_level_1, computer_move_level_2, computer_move_level_3)[args.level - 1]
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        parser.exit(1, "Could not open the selected camera.\n")
    matrices, previous = [], None
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            board = get_play_matrix(frame, matrices)
            if board is not None and not np.array_equal(board, previous):
                previous = board.copy()
                yellow, red = count_occurrences(board)
                if check_win(board):
                    message = "Yellow wins." if yellow > red else "Red wins."
                elif not find_legal_moves(board):
                    message = "Draw."
                elif yellow == red + 1:
                    message = get_next_move_sentence(choose(board) + 1)
                else:
                    message = get_player_move_sentence()
                print(message)
                if args.voice:
                    threading.Thread(target=announce, args=(message,), daemon=True).start()
            cv2.imshow("Connect Four", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
