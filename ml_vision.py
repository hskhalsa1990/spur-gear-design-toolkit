"""Count teeth in a face-on gear photo (dark gear, plain light background)."""
import cv2
import numpy as np


def count_teeth(gray):
    _, mask = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        raise ValueError("no gear found")
    pts = max(contours, key=cv2.contourArea)[:, 0, :].astype(float)
    m = cv2.moments(max(contours, key=cv2.contourArea))
    dx, dy = pts[:, 0] - m["m10"] / m["m00"], pts[:, 1] - m["m01"] / m["m00"]
    angle, radius = np.arctan2(dy, dx), np.hypot(dx, dy)
    order = np.argsort(angle)
    even = np.interp(np.linspace(-np.pi, np.pi, 2048, endpoint=False), angle[order],
                     radius[order], period=2 * np.pi)
    spectrum = np.abs(np.fft.rfft(even - even.mean()))
    return int(np.argmax(spectrum[8:200]) + 8)
