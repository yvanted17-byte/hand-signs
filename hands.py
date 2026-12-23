"""Make hand signs in front of your camera."""
import cv2

TITLE = "Hand signs - press Q to quit"


def main():
    camera = cv2.VideoCapture(0)

    ok, frame = camera.read()
    cv2.imshow(TITLE, frame)
    cv2.waitKey(0)  # wait until you press a key

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
