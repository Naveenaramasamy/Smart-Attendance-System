import face_recognition
import cv2
import os
import numpy as np

path = "dataset"

images = []
student_ids = []

# Load images
for file_name in os.listdir(path):
    image_path = os.path.join(path, file_name)
    img = face_recognition.load_image_file(image_path)
    images.append(img)

    student_id = os.path.splitext(file_name)[0]
    student_ids.append(student_id)

print("Loaded Student IDs:", student_ids)

# Encode faces
def find_encodings(images):
    encode_list = []
    for img in images:
        encodings = face_recognition.face_encodings(img)
        if len(encodings) > 0:
            encode_list.append(encodings[0])
    return encode_list

known_encodings = find_encodings(images)

print("Encoding completed.")

# Start webcam
cap = cv2.VideoCapture(0)

while True:
    success, frame = cap.read()

    # Resize for faster processing
    small_frame = cv2.resize(frame, (0, 0), None, 0.25, 0.25)
    rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    # Detect faces
    faces = face_recognition.face_locations(rgb_small)
    encodings = face_recognition.face_encodings(rgb_small, faces)

    for encode_face, face_loc in zip(encodings, faces):
        matches = face_recognition.compare_faces(known_encodings, encode_face)
        face_distances = face_recognition.face_distance(known_encodings, encode_face)

        match_index = np.argmin(face_distances)

        if matches[match_index]:
            student_id = student_ids[match_index]
        else:
            student_id = "Unknown"

        # Scale back up
        y1, x2, y2, x1 = face_loc
        y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4

        # Draw rectangle
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
        cv2.putText(frame, student_id, (x1, y2+25),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    cv2.imshow("Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()