import re

import cv2
import numpy as np
import json

from utils import chunks


def read_all_frames(video, target_fps=None):
    if target_fps is not None:
        orig_fps = video.get(cv2.CAP_PROP_FPS)
        skip = int(orig_fps / target_fps)
    i = 0
    while True:
        ret, frame = video.read()
        if not ret:
            break

        if target_fps is None or i % skip == 0:
            yield frame

        i += 1


def gt(t1, t2):
    return any(i1 is not None and i2 is not None and i1 > i2 for i1, i2 in zip(t1, t2))


BLUE = (255, 0, 0)
GREEN = (0, 255, 0)


# ---- Helper: extract LED signal from ROI over time ----
def extract_signal(video, *roi, visualize=False, target_fps=None):
    def _extract(frame):
        result = []
        frame_vis = frame.copy() if visualize else None
        for threshold, (x, y, w, h) in roi:
            if isinstance(threshold, (int, float)):
                roi_result = cv2.cvtColor(frame[y:y + h, x:x + w], cv2.COLOR_BGR2GRAY).mean() > threshold
            else:
                roi_result = gt(np.mean(frame[y:y + h, x:x + w], axis=(0, 1)), threshold)
            # roi_result = not roi_result
            if visualize:
                cv2.rectangle(frame_vis, (x, y), (x + w, y + h), GREEN if roi_result else BLUE, 1)
            result.append(roi_result)
        if visualize:
            cv2.imshow("video", frame_vis)
            cv2.waitKey(1)
        return tuple(result)

    return tuple(
        np.array(a)
        for a in
        zip(*[
            _extract(frame)
            for frame in
            read_all_frames(video, target_fps)
        ]))


def select_rois(video):
    # Grab first frame to select ROIs
    ret, frame = video.read()
    if not ret:
        raise RuntimeError("Cannot read video")
    print("Select ROI for SCL LED, then press ENTER")
    scl_roi = cv2.selectROI("Frame", frame, False)
    print("Select ROI for SDA LED, then press ENTER")
    sda_roi = cv2.selectROI("Frame", frame, False)
    cv2.destroyAllWindows()
    # Restart video
    video.set(cv2.CAP_PROP_POS_FRAMES, 0)
    print(scl_roi)
    print(sda_roi)
    return scl_roi, sda_roi


def extract_signals(filename, target_fps=None, visualize=False):
    cap = cv2.VideoCapture(filename)
    # sda_roi, scl_roi = select_rois(cap)

    scl_roi = (391, 785, 90, 90)
    sda_roi = (498, 792, 90, 90)

    scl, sda = extract_signal(cap,
                              (120, scl_roi),
                              ((200, None, None), sda_roi),
                              visualize=visualize,
                              target_fps=target_fps)
    cap.release()
    return scl, sda


# ---- Simple I2C decoder from SDA/SCL bitstreams ----
def decode_i2c_bitstream(scl, sda):
    frames = []
    i = 1
    n = len(scl)

    while i < n:
        # START: SDA falls while SCL high
        if sda[i - 1] and not sda[i] and scl[i]:
            bits = []
            i += 1
            while i < n:
                # STOP: SDA rises while SCL high 
                if not sda[i - 1] and sda[i] and scl[i]:
                    i += 1
                    break

                # sample on SCL rising edge
                if not scl[i - 1] and scl[i]:
                    bits.append(1 if sda[i] else 0)
                i += 1

            frames.append(bits)
        i += 1
    return frames


def bits2int(bits):
    val = 0
    assert len(bits) == 8
    for b in bits:
        assert b == 1 or b == 0
        val = (val << 1) | b
    return val


def decode_i2c_frame(frame):
    return [(bits2int(c[:8]), c[8]) for c in chunks(frame, 9)]


def dump_signals(scl, sda, filename):
    def _numpy_bool_list(lst):
        return [bool(i) for i in lst]

    with open(filename, "w") as fp:
        json.dump({"scl": _numpy_bool_list(scl), "sda": _numpy_bool_list(sda)}, fp)


def load_signals(filename):
    with open(filename, "rb") as fp:
        signals = json.load(fp)
        scl, sda = signals["scl"], signals["sda"]
        scl = np.asarray(scl)
        sda = np.asarray(sda)
        return scl, sda


def main():
    signals_cache_filename = "i2c/i2c.json"
    # scl, sda = extract_signals("i2c/PXL_20251228_181124377.mp4", visualize=True) # target_fps=2
    # dump_signals(scl, sda, signals_cache_filename)
    # 
    scl, sda = load_signals(signals_cache_filename)
    scl = np.invert(scl)
    sda = np.invert(sda)

    frames = decode_i2c_bitstream(scl, sda)
    assert len(frames) == 1
    byte_lst = []
    for b, ack in decode_i2c_frame(frames[0]):
        assert ack == 0
        byte_lst.append(b)
    assert byte_lst[0] & 0xF4 != 0xF4, "This frame uses 11-bit addressing mode"

    catsecret_str = bytes(byte_lst[1:]).decode()
    match = re.match(r"Play Hotwire with RFID-TAG, catsecret=(\d+)", catsecret_str)
    catsecret = int(match.group(1))
    print(catsecret)


if __name__ == '__main__':
    main()
