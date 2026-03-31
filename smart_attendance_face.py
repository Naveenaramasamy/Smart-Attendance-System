import os
from datetime import datetime
import cv2
import face_recognition
import numpy as np


def create_attendance_file():
    today = datetime.now().strftime("%d-%m-%Y")
    folder = "attendance"
    file_path = os.path.join(folder, f"attendance_{today}.csv")

    if not os.path.exists(file_path):
        with open(file_path, "w") as f:
            f.write("StudentID,Name,Department,Date,Time\n")

    return file_path, today


def get_student_details(student_id):
    with open("students.csv", "r") as f:
        lines = f.readlines()[1:]

        for line in lines:
            line = line.strip()
            if not line:
                continue

            parts = line.split(",")
            if len(parts) >= 3:
                file_id = parts[0].strip()
                name = parts[1].strip()
                dept = parts[2].strip()

                if student_id == file_id:
                    return name, dept

    return None, None


def is_already_marked(student_id, file_path):
    if not os.path.exists(file_path):
        return False

    with open(file_path, "r") as f:
        records = f.readlines()[1:]

        for record in records:
            record = record.strip()
            if not record:
                continue

            parts = record.split(",")
            if student_id == parts[0].strip():
                return True

    return False


def mark_attendance(file_path, student_id, name, dept, today):
    current_time = datetime.now().strftime("%H:%M:%S")
    with open(file_path, "a") as f:
        f.write(f"{student_id},{name},{dept},{today},{current_time}\n")


def find_encodings(images):
    encode_list = []
    valid_ids = []

    for img, student_id in images:
        encodings = face_recognition.face_encodings(img)

        if len(encodings) > 0:
            encode_list.append(encodings[0])
            valid_ids.append(student_id)
        else:
            print(f"⚠ No face found in image for ID {student_id}")

    return encode_list, valid_ids


# Load dataset
path = "dataset"
dataset_images = []

for file_name in os.listdir(path):
    image_path = os.path.join(path, file_name)

    if not (file_name.endswith(".jpg") or file_name.endswith(".jpeg") or file_name.endswith(".png")):
        continue

    img = face_recognition.load_image_file(image_path)
    student_id = os.path.splitext(file_name)[0]
    dataset_images.append((img, student_id))

known_encodings, student_ids = find_encodings(dataset_images)

print("Loaded Student IDs:", student_ids)
print("Encoding completed for", len(known_encodings), "images.")

file_path, today = create_attendance_file()

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Stricter threshold to reduce false matches
THRESHOLD = 0.40

while True:
    success, frame = cap.read()
    if not success:
        print("❌ Camera not working.")
        break

    small_frame = cv2.resize(frame, (0, 0), None, 0.25, 0.25)
    rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    faces = face_recognition.face_locations(rgb_small)
    encodings = face_recognition.face_encodings(rgb_small, faces)

    for encode_face, face_loc in zip(encodings, faces):
        if len(known_encodings) == 0:
            display_text = "No Known Faces"
        else:
            face_distances = face_recognition.face_distance(known_encodings, encode_face)
            match_index = np.argmin(face_distances)
            best_distance = face_distances[match_index]

            student_id = "Unknown"
            display_text = f"Unknown ({best_distance:.2f})"

            if best_distance < THRESHOLD:
                student_id = student_ids[match_index]
                name, dept = get_student_details(student_id)

                if name is not None:
                    if not is_already_marked(student_id, file_path):
                        mark_attendance(file_path, student_id, name, dept, today)
                        display_text = f"{student_id} - Marked ({best_distance:.2f})"
                    else:
                        display_text = f"{student_id} - Already Marked ({best_distance:.2f})"
                else:
                    display_text = f"{student_id} - Not in CSV"

        y1, x2, y2, x1 = face_loc
        y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            frame,
            display_text,
            (x1, y2 + 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (0, 255, 0),
            2
        )

    cv2.imshow("Smart Attendance with Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()