import random
import time
import glob
import cv2
import numpy as np


def show_number(n: int) -> None:
    if n < 0 or n > 99:
        raise ValueError("n must be between 0 and 99")

    im10 = cv2.imread(f"./hands/{abs(int(n / 10) * 10):{'0'}{2}}.png", 1)
    im10 = cv2.resize(im10, (600, 600), interpolation=cv2.INTER_AREA)
    im1 = cv2.imread(f"./hands/{n % 10}.png", 1)
    im1 = cv2.resize(im1, (600, 600), interpolation=cv2.INTER_AREA)

    im_h = cv2.hconcat([im10, im1])
    cv2.imshow(f"hands {n}", im_h)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def main():
    print("Generates a sequence of random numbers between 0 and 1 with a sign")

    n = random.randrange(100)
    print(f"START IN {n}")
    time.sleep(1)
    for i in range(100):
        new_n = random.randrange(-n, 100 - n)
        n += new_n
        print(n)
        show_number(n)

    print(f"n = {n}")


if __name__ == '__main__':
    main()
