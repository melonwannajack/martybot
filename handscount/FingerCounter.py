import cv2
import time
import os
import HandTrackingModule as htm

wCam, hCam = 1024, 768

cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
on_air = True

hands_folder_images = "hands"
hands_png_filenames = os.listdir(hands_folder_images)
print(hands_png_filenames)

overlay_list = []


def read_image(n):
    im10 = cv2.imread(f"hands/{abs(int(n / 10) * 10):{'0'}{2}}.png", 1)
    im10 = cv2.resize(im10, (150, 150), interpolation=cv2.INTER_AREA)
    im1 = cv2.imread(f"hands/{n % 10}.png", 1)
    im1 = cv2.resize(im1, (150, 150), interpolation=cv2.INTER_AREA)

    im_h = cv2.hconcat([im10, im1])
    return im_h


while on_air:
    success, img = cap.read()

    img[-150:, 0:300] = read_image(10)
    cv2.putText(img, f'FPS:', (400, 70), cv2.FONT_HERSHEY_PLAIN,
                3, (255, 10, 0), 3)
    cv2.imshow("Image", img)
    cv2.waitKey(1)
