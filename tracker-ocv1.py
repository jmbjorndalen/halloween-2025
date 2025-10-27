#!/usr/bin/env python

# Experimental motion and face detection based on 
# - https://github.com/safaabbes/Motion-Detection-Techniques-using-OpenCV.git
# - https://www.geeksforgeeks.org/python/opencv-python-program-face-detection/
import json
import time
import asyncio
import aiomqtt
import numpy as np
import cv2
from picamera2 import Picamera2

from common import TOPIC_CAM_COG, TOPIC_CAM_FACES

background = None
MAX_FRAMES = 1000
THRESH = 60
ASSIGN_VALUE = 255
ALPHA = 0.1

# Need the trained data / xml file locally
face_classifier = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")


def update_background(current_frame, prev_bg, alpha):
    bg = alpha * current_frame + (1 - alpha) * prev_bg
    bg = np.uint8(bg)
    return bg

def update_center(center, old_center, alpha):
    if old_center is None:
        return center
    return [int(alpha * cn + (1 - alpha) * co) for cn, co in zip(center, old_center)]


def face_detect(gray):
    """Returns a list with information about detected faces"""
    def tx(x):
        return float(x / gray.shape[0])
    def ty(y):
        return float(y / gray.shape[1])
    face = face_classifier.detectMultiScale(gray, 1.3, 5)
    faces = []
    for (x, y, w, h) in face:
        desc = {
            'weight': w * h / (gray.shape[0] * gray.shape[1]),
            'x' : tx(x),
            'y' : ty(y),
            'w' : tx(w),
            'h' : ty(h),
            'cx' : tx(x + w / 2),
        }
        faces.append(desc)
        print("Face", desc)
    return faces


def get_center(diff):
    """Returns center of gravity and weight, where cog[0] = x axis"""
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

    # Coordinates for drawing the center are swapped compared to what is computed above.
    center = center[1], center[0]
    # print(center, diff.shape, weight)
    return center, weight[0]


class MotionDetector:
    def __init__(self):
        self.background = None
        self.frame = None
        self.initialized = False
        self.center = None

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
        self.initialized = True

    def get_cog(self):
        if not self.initialized:
            return None

        y_range, x_range = self.frame.shape[:2]  # nb : y, x
        old_center = self.center
        self.center, cweight = get_center(self.diff)
        self.center = update_center(self.center, old_center, ALPHA)
        rel_center = {
            'weight' : cweight / (x_range * y_range),
            'cx'     : self.center[0] / x_range, 
        }
        return rel_center


def print_center(rel_center):
    w = rel_center['weight']
    px = int(rel_center['cx'] * 20)
    s = "." * px + "X" + "." * (20 - px - 1)
    print("center", s, rel_center)

    
async def detector():
    mdet = MotionDetector()
    pc2 = Picamera2()
    pc2.start()
    # cap = cv2.VideoCapture(0)
    center = None
    print("Got to the main loop")
    while True:
        try:
            async with aiomqtt.Client("localhost") as client:
                while True:
                    frame = pc2.capture_array()
                    ts = time.time()
                    x_range = frame.shape[1]
                    mdet.update(frame)
                    if mdet.initialized:
                        cog = mdet.get_cog()
                        if cog is not None and cog['weight'] > 0.002:
                            cog['time'] = ts
                            print_center(cog)
                            await client.publish(TOPIC_CAM_COG, payload=json.dumps(cog))
                        faces = face_detect(mdet.frame_gray)
                        if faces:
                            for f in faces:
                                f['time'] = ts
                            await client.publish(TOPIC_CAM_FACES, payload=json.dumps(faces))
                    if cv2.waitKey(1) == ord('e'): #  or not ret:
                        break
        except aiomqtt.MqttError:
            print(f"Connection lost, reconnecting")
            await asyncio.sleep(2)
                    

asyncio.run(detector())
# When everything done, release the capture
# pc2.release()
