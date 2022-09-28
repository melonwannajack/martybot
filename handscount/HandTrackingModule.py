import math

import cv2
import mediapipe as mp
import time
import random


class handDetector():
    def __init__(self, mode=False, maxHands=2, modelComplexity=1, detectionCon=0.75, trackCon=0.75):
        self.mode = mode
        self.maxHands = maxHands
        self.modelComplex = modelComplexity
        self.detectionCon = detectionCon
        self.trackCon = trackCon

        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(self.mode, self.maxHands, self.modelComplex,
                                        self.detectionCon, self.trackCon)
        self.mpDraw = mp.solutions.drawing_utils

    def findHands(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)
        # print(results.multi_hand_landmarks)

        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                if draw:
                    self.mpDraw.draw_landmarks(img, handLms,
                                               self.mpHands.HAND_CONNECTIONS)
        return img

    def findDistance(self, p1, p2):
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        return cx, cy, 0

    def findPosition(self, img, handNo=0, draw=True):
        lmList = []
        h, w, c = img.shape

        if self.results.multi_hand_landmarks:
            n = 0
            for index, myHand in enumerate(self.results.multi_hand_landmarks):
                hand_label = self.results.multi_handedness[index].classification[0].label
                wrist = myHand.landmark[0].x, myHand.landmark[0].y, myHand.landmark[0].z
                h_0_4 = myHand.landmark[4].x, myHand.landmark[4].y, myHand.landmark[4].z
                h_1_4 = myHand.landmark[8].x, myHand.landmark[8].y, myHand.landmark[8].z
                h_2_4 = myHand.landmark[12].x, myHand.landmark[12].y, myHand.landmark[12].z
                h_3_4 = myHand.landmark[16].x, myHand.landmark[16].y, myHand.landmark[16].z
                h_4_4 = myHand.landmark[20].x, myHand.landmark[20].y, myHand.landmark[20].z

                h_1_0 = myHand.landmark[5].x, myHand.landmark[5].y, myHand.landmark[5].z
                h_4_0 = myHand.landmark[17].x, myHand.landmark[17].y, myHand.landmark[17].z


                hand_center = [sum(x)/len(x) for x in zip(*[wrist, h_1_0, h_4_0])]

                h1x0, h1y0 = (int(h_1_0[0] * w), int(h_1_0[1] * h))
                h4x0, h4y0 = (int(h_4_0[0] * w), int(h_4_0[1] * h))

                wrist_x, wrist_y = (int(wrist[0] * w), int(wrist[1] * h))
                h0x, h0y = (int(h_0_4[0] * w), int(h_0_4[1] * h))
                h1x, h1y = (int(h_1_4[0] * w), int(h_1_4[1] * h))
                h2x, h2y = (int(h_2_4[0] * w), int(h_2_4[1] * h))
                h3x, h3y = (int(h_3_4[0] * w), int(h_3_4[1] * h))
                h4x, h4y = (int(h_4_4[0] * w), int(h_4_4[1] * h))
                cx, cy = (int(hand_center[0] * w), int(hand_center[1] * h))

                wrist_radio_image = int(math.dist((cx, cy), (wrist_x, wrist_y)))
                #cv2.circle(img, (cx, cy), wrist_radio_image, (255, 0, 33))
                #cv2.circle(img, (cx, cy), 1, (255, 0, 33))

                off_set = 1.5
                hand_number = 0
                if wrist_radio_image * (off_set + 0.2) < int(math.dist((cx, cy), (h0x, h0y))):
                    #cv2.circle(img, (h0x, h0y), 5, (255, 111, 133))
                    hand_number += 5
                if wrist_radio_image * off_set < int(math.dist((cx, cy), (h1x, h1y))) :
                    #cv2.circle(img, (h1x, h1y), 5, (255, 111, 133))
                    hand_number += 1
                if wrist_radio_image * off_set < int(math.dist((cx, cy), (h2x, h2y))) :
                    #cv2.circle(img, (h2x, h2y), 5, (255, 111, 133))
                    hand_number += 1

                if wrist_radio_image * off_set < int(math.dist((cx, cy), (h3x, h3y))) :
                    #cv2.circle(img, (h3x, h3y), 5, (255, 111, 133))
                    hand_number += 1

                if wrist_radio_image * off_set < int(math.dist((cx, cy), (h4x, h4y))) :
                    #cv2.circle(img, (h4x, h4y), 5, (255, 111, 133))
                    hand_number += 1

                #cv2.circle(img, (h1x0, h1y0), 5, (0, 0, 133))
                #cv2.circle(img, (h4x0, h4y0), 5, (0, 0, 133))
                #cv2.circle(img, (wrist_x, wrist_y), 5, (0, 0, 133))
                if hand_label == 'Left':
                    hand_number *= 10
                cv2.putText(img, str(hand_number), (wrist_x, wrist_y), cv2.FONT_HERSHEY_PLAIN, 2, (100, 100, 20), 2)
                n += hand_number
            # cv2.putText(img, str(n), (300, 170), cv2.FONT_HERSHEY_PLAIN, 3, (255, 10, 0), 3)
            return n


def main():
    pTime = 0
    cTime = 0
    cap = cv2.VideoCapture(0)
    detector = handDetector()
    final_number = 0
    number_to_add = random.randrange(-final_number, 100 - final_number)
    # number_to_add = random.randrange(0, 9)

    while True:
        success, img = cap.read()
        img = cv2.flip(img, 1)

        cv2.putText(img, str(final_number), (300, 120), cv2.FONT_HERSHEY_PLAIN, 1, (25, 100, 0), 1)
        img = detector.findHands(img, True)
        lmList = detector.findPosition(img)

        cv2.putText(img, str(number_to_add), (300, 70), cv2.FONT_HERSHEY_PLAIN, 5, (0, 255, 0), 5)

        if final_number + number_to_add == lmList:
            final_number += number_to_add
            number_to_add = random.randrange(-10, 10)
            if final_number + number_to_add < 0:
                number_to_add = random.randrange(0, 10)
            if final_number + number_to_add > 100:
                number_to_add = random.randrange(-10, 0)

            # number_to_add = random.randrange(final_number - 9, 9 - final_number)


        cTime = time.time()
        fps = 1 / (cTime - pTime)
        pTime = cTime


        cv2.imshow("Image", img)
        cv2.waitKey(1)


if __name__ == "__main__":
    main()
