#!/usr/bin/env python

# Experimental motion and face detection based on 
# - https://github.com/safaabbes/Motion-Detection-Techniques-using-OpenCV.git
# - https://www.geeksforgeeks.org/python/opencv-python-program-face-detection/
import numpy as np
import cv2
from picamera2 import Picamera2

background = None
MAX_FRAMES = 1000
THRESH = 60
ASSIGN_VALUE = 255
ALPHA = 0.1


def update_background(current_frame, prev_bg, alpha):
    bg = alpha * current_frame + (1 - alpha) * prev_bg
    bg = np.uint8(bg)
    return bg

def update_center(center, old_center, alpha):
    if old_center is None:
        return center
    return [int(alpha * cn + (1 - alpha) * co) for cn, co in zip(center, old_center)]


# Need the trained data / xml file locally
face_classifier = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")


# https://www.geeksforgeeks.org/python/opencv-python-program-face-detection/
def face_detect(gray, render):
    face = face_classifier.detectMultiScale(gray, 1.3, 5)
    for (x, y, w, h) in face:
        cv2.rectangle(render, (x, y), (x + w, y + h), (0, 255, 0), 4)
        print("Face", (x, y, w, h))



class MotionDetector:
    def __init__(self):
        self.background = None
        self.frame = None
        self.initialized = False
        self.do_draw = False


    def update(self, frame):
        self.frame = frame
        self.frame_gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        if self.background is None:
            self.background = self.frame_gray

        # Background subtraction
        # print(self.background.shape, self.frame_gray.shape)
        self.diff = cv2.absdiff(self.background, self.frame_gray)
        # Mask thresholding
        ret, self.motion_mask = cv2.threshold(self.diff, THRESH, ASSIGN_VALUE, cv2.THRESH_BINARY)
        # Update background
        self.background = update_background(self.frame_gray, self.background, alpha = ALPHA)
        self.draw = cv2.cvtColor(self.motion_mask, cv2.COLOR_GRAY2RGB)
        self.initialized = True

    def draw_imgs(self):
        if self.initialized and self.do_draw:
            cv2.imshow('Background', self.background)
            cv2.imshow('Motion mask', self.draw)


# TODO: should only consider diffs that have more than X pixels (or something).
# - just let eyes stay where the last center was if a new one is not found
def get_center(diff):
    # oneliner from https://stackoverflow.com/questions/65304623/calculating-the-center-of-mass-of-a-binary-image-opencv-python
    det = np.where(diff >= THRESH)
    center = [np.average(ind) for ind in det]
    weight = [len(ind) for ind in det]

    # TODO: need a better way to clean up NaN, np.nan and None
    # center = [x.astype(int)for x in centerf]
    # for now, just set coord to center of image
    def conv(v, s):
        if v < 0 or np.isnan(v) or v == None:
            v = s // 2
        return int(v)

    for i, _ in enumerate(center):
        center[i] = conv(center[i], diff.shape[i])

    # coordinates for drawing the center are swapped compared to what is computed above.
    center = center[1], center[0]
    # print(center, diff.shape, weight)
    return center, weight[0]


mdet = MotionDetector()
pc2 = Picamera2()
pc2.start()
# cap = cv2.VideoCapture(0)


center = None
print("Got to the main loop")
for t in range(MAX_FRAMES):
    # Capture frame-by-frame
    # ret, frame = cap.read()
    # print("Frame ", t)
    frame = pc2.capture_array()
    x_range = frame.shape[1]
    # print("Frame ", t, "type", type(frame), frame.shape)
    mdet.update(frame)
    if mdet.initialized:
        old_center = center
        center, cweight = get_center(mdet.diff)
        if cweight > 100:
            cx = center[0]
            px = int((cx / x_range) * 20)
            s = "." * px + "X" + "." * (20 - px - 1)
            print("center", s, cx, cweight, cx / x_range)
        cv2.circle(mdet.draw, center, 20, (255, 0, 0), 2)
        center = update_center(center, old_center, ALPHA)
        cv2.circle(mdet.draw, center, 20, (255, 0, 255), 2)
        face_detect(mdet.frame_gray, mdet.draw)
    mdet.draw_imgs()

    if cv2.waitKey(1) == ord('e'): #  or not ret:
        break

# When everything done, release the capture
# cap.release()
# cv2.destroyAllWindows()


