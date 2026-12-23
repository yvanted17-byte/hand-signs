"""Make hand signs in front of your camera."""
import cv2

TITLE = "Hand signs - press Q to quit"


def main():
    camera = cv2.VideoCapture(0)

    while True:
        ok, frame = camera.read()
        frame = cv2.flip(frame, 1)  # like a mirror

        cv2.imshow(TITLE, frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
