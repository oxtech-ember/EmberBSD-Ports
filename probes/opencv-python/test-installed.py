# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Test the installed cv2 module with synthetic camera data."""

import cv2 as cv
import numpy as np


def check(condition, description):
    if not condition:
        raise ValueError(description)


def main():
    check(cv.__version__.split(".")[0] == "5", cv.__version__)
    check(cv.CascadeClassifier().empty(), "xobjdetect")
    for name in ("face", "ml", "plot", "legacy", "aruco"):
        check(hasattr(cv, name), name)

    marker_id = 11
    dictionary = cv.aruco.getPredefinedDictionary(cv.aruco.DICT_4X4_50)
    marker = cv.aruco.generateImageMarker(dictionary, marker_id, 96)
    image = np.pad(marker, 16, constant_values=255)
    ok, png = cv.imencode(".png", image)
    check(ok, "PNG encode")
    decoded = cv.imdecode(png, cv.IMREAD_GRAYSCALE)
    np.testing.assert_array_equal(decoded, image)
    detector = cv.aruco.ArucoDetector(dictionary)
    _, ids, _ = detector.detectMarkers(decoded)
    np.testing.assert_array_equal(ids, [marker_id])

    recognizer = cv.face.LBPHFaceRecognizer_create()
    recognizer.train([image], np.array([7], dtype=np.int32))
    label, score = recognizer.predict(decoded)
    check(label == 7 and score < 1e-8, "LBPH match")

    camera = np.array([[100., 0., 64.], [0., 100., 64.], [0., 0., 1.]])
    distortion = np.zeros((5, 1))
    translation = np.array([[-0.1], [0.], [0.]])
    size = (image.shape[1], image.shape[0])
    left, _, projection, _, disparity, _, _ = cv.stereoRectify(
        camera, distortion, camera, distortion, size, np.eye(3), translation
    )
    check(np.isfinite(disparity).all(), "stereo rectification")
    x, y = cv.initUndistortRectifyMap(
        camera, distortion, left, projection, size, cv.CV_32FC1
    )
    np.testing.assert_array_equal(cv.remap(image, x, y, cv.INTER_NEAREST), image)
    print("CHECK-VISION", cv.__version__, np.__version__, int(ids[0]), label)


if __name__ == "__main__":
    main()
