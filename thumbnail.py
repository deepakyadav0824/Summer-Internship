import cv2
import os

def generate_thumbnail(video_path, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        return None

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps > 0:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(fps * 5))

    success, frame = cap.read()

    if not success:
        cap.release()
        return None

    filename = os.path.splitext(os.path.basename(video_path))[0] + ".jpg"
    thumbnail_path = os.path.join(output_folder, filename)

    cv2.imwrite(thumbnail_path, frame)

    cap.release()

    return filename