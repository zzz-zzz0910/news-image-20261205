"""Entry point: render the news image to image.png next to this file."""

import os

from make_image import render


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "image.png")
    img = render(os.path.join(here, "stories.json"))
    img.save(out)
    print("wrote %s (%dx%d, %d bytes)" % (out, img.width, img.height,
                                          os.path.getsize(out)))


if __name__ == "__main__":
    main()
