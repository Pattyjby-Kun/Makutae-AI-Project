import cv2

def capture_image(filename="captured.jpg"):
    cam = cv2.VideoCapture(0)
    ret, frame = cam.read()
    if ret:
        cv2.imwrite(filename, frame)
        cam.release()
        return filename
    cam.release()
    return None
