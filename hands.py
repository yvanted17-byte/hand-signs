"""Make hand signs in front of your camera."""
import cv2

TITLE = "Hand signs - press Q to quit"


def window_is_open():
    """Return False if somebody closed the window with the X."""
    try:
        return cv2.getWindowProperty(TITLE, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:
        return False


def main():
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("No camera found. Is another program using it?")
        return

    while True:
        ok, frame = camera.read()
        if not ok:
            print("The camera does not send pictures.")
            break
        frame = cv2.flip(frame, 1)  # like a mirror

        cv2.imshow(TITLE, frame)
        if cv2.waitKey(1) & 0xFF == ord("q") or not window_is_open():
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
