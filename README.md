Halloween mask hack for 2025
========================

At the moment, it's unfinished testing / figuring out code. 

The idea is that a camera tracking process reads the Pi camera and
uses OpenCV to a) do simple motion tracking and b) find/track faces.
The motion tracking is translated to a single 0-1.0 coordinate (center
of gravity of the detected pixels), while the face tracking is
recorded as size and x-location of the faces.

These are then sent as messages to a local mqtt server.  There is one
stream for change detection and one for faces. Each face message is a
list of all faces detected in the corresponding image.

Then a set of other processes listen to these streams to move servos
for eyes (tracking motion), change colour and intensity of light
behind the eyes and perhaps control some audio. 

The "testing" directory is for small scripts I used to figure out
APIs, pwm control of the servos etc.


Setting up the Pi
--------------------

I'm using a standard non-desktop version of the Rasberry Pi OS. 

Use the setup-pi.sh script to install a few things on the Pi and set
up the mqtt server. The mqtt server should then run as local only
without authentiction.

haarcascade_frontalface_default.xml is from the OpenCV distribution
(https://github.com/opencv/opencv.git ).
I just did a git clone of opencv and added a link to
opencv/data/haarcascades/haarcascade_frontalface_default.xml.


For servo control, the default pwm control on the Pi appears to use
software control. This causes jitter, especially when the Pi is busy 
with camere and OpenCV. 

This library has a daemon that can be installed (probably run as
root). Then the pigpio module for Python can be used to communicate
with the daemon for much better results.
- https://abyz.me.uk/rpi/pigpio/download.html


Some suggestions online suggest adding this to /boot/firmware/config.txt
to enable hardware control of the correct pins:_ 

    `dtoverlay=pwm-2chan,pin=12,func=4,pin2=13,func2=4`

I did not get that to work. It may be incorrect as this seemed to work better: 

    `dtoverlay=pwm,pin=12,func=4,pin2=13,func2=4`

I do not know if this is necessary with pigpio.

