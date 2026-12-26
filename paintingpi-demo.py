import base64
import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import gmpy2
import numpy as np
from PIL import Image


WEB_WIDTH, WEB_HEIGHT = 128, 128


def _pi_fraction_scaled_integer(scale: gmpy2.mpz, target_bits: int) -> int:
    guard_bits = 128

    with gmpy2.context(gmpy2.get_context()) as ctx:
        while True:
            ctx.precision = target_bits + guard_bits

            ctx.round = gmpy2.RoundDown
            lower = int(gmpy2.floor((gmpy2.const_pi() - 3) * scale))

            ctx.round = gmpy2.RoundUp
            upper = int(gmpy2.floor((gmpy2.const_pi() - 3) * scale))

            if lower == upper:
                return lower

            guard_bits *= 2


def pi_fraction_bytes(num_bytes: int) -> bytes:
    """Return the first num_bytes of pi's fractional part."""
    if num_bytes < 0:
        raise ValueError("num_bytes must be non-negative")
    if num_bytes == 0:
        return b""

    target_bits = num_bytes * 8
    scale = gmpy2.mpz(1) << target_bits
    value = _pi_fraction_scaled_integer(scale, target_bits)
    return value.to_bytes(num_bytes, "big")


def pi_fraction_decimal_digits(num_digits: int) -> str:
    """Return the first num_digits of pi's decimal fractional part."""
    if num_digits < 0:
        raise ValueError("num_digits must be non-negative")
    if num_digits == 0:
        return ""

    target_bits = math.ceil(num_digits * math.log2(10))
    scale = gmpy2.mpz(10) ** num_digits
    value = _pi_fraction_scaled_integer(scale, target_bits)
    return gmpy2.digits(gmpy2.mpz(value)).zfill(num_digits)


class PiImageRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlsplit(self.path).path
        if path == "/api/pi":
            self._send_pi_data()
        elif path in ("/", "/index.html"):
            self._send_file()
        else:
            self.send_error(404)

    def _send_pi_data(self) -> None:
        pixel_count = WEB_WIDTH * WEB_HEIGHT
        raw_bytes = pi_fraction_bytes(pixel_count * 3)
        decimal_digits = pi_fraction_decimal_digits(pixel_count)
        response = json.dumps(
            {
                "width": WEB_WIDTH,
                "height": WEB_HEIGHT,
                "pixels": base64.b64encode(raw_bytes).decode("ascii"),
                "decimal_digits": decimal_digits,
            }
        ).encode("utf-8")
        self._send_response(response, "application/json; charset=utf-8")

    def _send_file(self) -> None:
        html = Path(__file__).with_name("index.html").read_bytes()
        self._send_response(html, "text/html; charset=utf-8")

    def _send_response(self, body: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    width, height = 512, 512
    num_pixels = width * height

    print("Calculating pi bytes...", flush=True)
    raw_bytes = pi_fraction_bytes(num_pixels * 3)

    img_array = np.frombuffer(raw_bytes, dtype=np.uint8).reshape(
        (height, width, 3)
    )
    Image.fromarray(img_array, mode="RGB").save("pi_hex_fast.png")
    print("Saved pi_hex_fast.png")


if __name__ == "__main__":
    main()
